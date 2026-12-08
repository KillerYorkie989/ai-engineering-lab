from collections.abc import Iterator
from unittest.mock import Mock, call, patch

import httpx
import pytest
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    PermissionDeniedError,
    RateLimitError,
)

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.errors import (
    AIAuthenticationError,
    AIConnectionError,
    AIProviderError,
    AIQuotaExceededError,
    AIRateLimitError,
    AIResponseError,
    AITimeoutError,
    AIUpstreamError,
)
from ai_engineering_lab.ai.openai_provider import OpenAIProvider

OPENAI_PATCH_TARGET = "ai_engineering_lab.ai.openai_provider.OpenAI"


# ============================================================
# Reusable fixtures
# ============================================================


@pytest.fixture
def mock_openai() -> Iterator[Mock]:
    with patch(OPENAI_PATCH_TARGET) as mocked_sdk:
        yield mocked_sdk


@pytest.fixture
def mock_client(mock_openai: Mock) -> Mock:
    return mock_openai.return_value


@pytest.fixture
def provider(mock_openai: Mock) -> OpenAIProvider:
    return OpenAIProvider(
        api_key="fake-test-key",
        model="test-model",
    )


@pytest.fixture
def api_request() -> httpx.Request:
    return httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )


# ============================================================
# Initialization and configuration
# ============================================================


def test_openai_provider_initializes_sdk(
    mock_openai: Mock,
) -> None:
    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="test-model",
        max_output_tokens=500,
    )

    mock_openai.assert_called_once_with(
        api_key="fake-test-key",
        timeout=30.0,
        max_retries=2,
    )

    assert provider._client is mock_openai.return_value


def test_openai_provider_preserves_configuration(
    mock_openai: Mock,
) -> None:
    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="custom-test-model",
        max_output_tokens=1500,
    )

    assert provider._model == "custom-test-model"
    assert provider._max_output_tokens == 1500


def test_openai_provider_defaults_max_output_tokens(
    mock_openai: Mock,
) -> None:
    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="custom-test-model",
    )

    assert provider._max_output_tokens == 500


@pytest.mark.parametrize(
    "api_key",
    [None, "", "   "],
)
def test_openai_provider_rejects_invalid_api_key(
    api_key: str | None,
    mock_openai: Mock,
) -> None:
    with pytest.raises(
        ValueError,
        match="OPENAI_API_KEY is required",
    ):
        OpenAIProvider(
            api_key=api_key,
            model="test-model",
        )

    mock_openai.assert_not_called()


def test_openai_provider_implements_interface(
    provider: OpenAIProvider,
) -> None:
    assert isinstance(provider, AIProvider)


# ============================================================
# Successful response generation
# ============================================================


def test_openai_provider_generates_response(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Hello from AI")

    result = provider.generate("Say hello")

    assert result.text == "Hello from AI"


def test_openai_provider_preserves_multiline_response(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    expected = "Step 1: Collect data\nStep 2: Process data\nStep 3: Return results"

    mock_client.responses.create.return_value = Mock(output_text=expected)

    result = provider.generate("Explain the workflow")

    assert result.text == expected


def test_openai_provider_preserves_unicode_response(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    expected = "Hello, 世界! Café 🎬"

    mock_client.responses.create.return_value = Mock(output_text=expected)

    result = provider.generate("Generate a multilingual greeting")

    assert result.text == expected


def test_openai_provider_preserves_response_whitespace(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    expected = "  Generated response  \n"

    mock_client.responses.create.return_value = Mock(output_text=expected)

    result = provider.generate("Generate formatted text")

    assert result.text == expected


def test_openai_provider_handles_multiple_requests(
    mock_openai: Mock,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.side_effect = [
        Mock(output_text="First response"),
        Mock(output_text="Second response"),
    ]

    first_result = provider.generate("First prompt")
    second_result = provider.generate("Second prompt")

    assert first_result.text == "First response"
    assert second_result.text == "Second response"

    assert mock_client.responses.create.call_count == 2

    mock_openai.assert_called_once()


# ============================================================
# SDK request verification
# ============================================================


def test_openai_provider_sends_correct_request(
    mock_client: Mock,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Test response")

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="custom-test-model",
        max_output_tokens=750,
    )

    result = provider.generate("Explain SQL joins")

    assert result.text == "Test response"

    mock_client.responses.create.assert_called_once_with(
        model="custom-test-model",
        input="Explain SQL joins",
        max_output_tokens=750,
        store=False,
    )


def test_openai_provider_sends_default_tokens_limit(
    mock_client: Mock,
) -> None:
    mock_client.responses.create.return_value = Mock(
        output_text="Default tokens response"
    )

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="default-tokens-model",
    )

    result = provider.generate("Explain recursion")

    assert result.text == "Default tokens response"

    mock_client.responses.create.assert_called_once_with(
        model="default-tokens-model",
        input="Explain recursion",
        max_output_tokens=500,
        store=False,
    )


@pytest.mark.parametrize(
    ("model", "max_output_tokens"),
    [
        ("test-model-a", 1),
        ("test-model-b", 1500),
        ("test-model-c", 4096),
    ],
)
def test_openai_provider_forwards_configuration(
    model: str,
    max_output_tokens: int,
    mock_client: Mock,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Test response")

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model=model,
        max_output_tokens=max_output_tokens,
    )

    provider.generate("Test prompt")

    mock_client.responses.create.assert_called_once_with(
        model=model,
        input="Test prompt",
        max_output_tokens=max_output_tokens,
        store=False,
    )


def test_openai_provider_preserves_input_prompt(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Test response")

    prompt = "  Classify this title:\n映画 🎬  "

    provider.generate(prompt)

    kwargs = mock_client.responses.create.call_args.kwargs

    assert kwargs["input"] == prompt


def test_openai_provider_disables_response_storage(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Test response")

    provider.generate("Hello")

    kwargs = mock_client.responses.create.call_args.kwargs

    assert kwargs["store"] is False


def test_openai_provider_sends_multiple_correct_requests(
    mock_client: Mock,
) -> None:
    mock_client.responses.create.side_effect = [
        Mock(output_text="First response"),
        Mock(output_text="Second response"),
    ]

    provider = OpenAIProvider(
        api_key="fake-test-key",
        model="test-model",
        max_output_tokens=750,
    )

    provider.generate("First prompt")
    provider.generate("Second prompt")

    expected_calls = [
        call(
            model="test-model",
            input="First prompt",
            max_output_tokens=750,
            store=False,
        ),
        call(
            model="test-model",
            input="Second prompt",
            max_output_tokens=750,
            store=False,
        ),
    ]

    assert mock_client.responses.create.call_args_list == expected_calls


# ============================================================
# Empty and invalid response validation
# ============================================================


@pytest.mark.parametrize(
    "output_text",
    [
        "",
        "   ",
        "\n",
        "\t",
        "\n\t  ",
    ],
)
def test_openai_provider_rejects_empty_response(
    output_text: str,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text=output_text)

    with pytest.raises(AIResponseError):
        provider.generate("Test prompt")

    mock_client.responses.create.assert_called_once()


def test_openai_provider_rejects_none_response(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text=None)

    with pytest.raises(AIResponseError):
        provider.generate("Test prompt")

    mock_client.responses.create.assert_called_once()


@pytest.mark.parametrize(
    "output_text",
    [
        0,
        123,
        True,
        ["Hello"],
        {"text": "Hello"},
        b"Hello",
    ],
)
def test_openai_provider_rejects_invalid_response_type(
    output_text: object,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text=output_text)

    with pytest.raises(AIResponseError):
        provider.generate("Test prompt")

    mock_client.responses.create.assert_called_once()


# ============================================================
# External service exception propagation
# ============================================================


def _status_error(
    error_type: type[APIStatusError],
    status_code: int,
    api_request: httpx.Request,
    body: object = None,
) -> APIStatusError:
    response = httpx.Response(status_code=status_code, request=api_request)
    return error_type("secret upstream detail", response=response, body=body)


@pytest.mark.parametrize(
    ("make_error", "expected"),
    [
        (lambda r: APIConnectionError(request=r), AIConnectionError),
        (lambda r: APITimeoutError(request=r), AITimeoutError),
        (lambda r: _status_error(BadRequestError, 400, r), AIUpstreamError),
        (lambda r: _status_error(AuthenticationError, 401, r), AIAuthenticationError),
        (
            lambda r: _status_error(PermissionDeniedError, 403, r),
            AIAuthenticationError,
        ),
        (lambda r: _status_error(RateLimitError, 429, r), AIRateLimitError),
        (
            lambda r: _status_error(
                RateLimitError, 429, r, body={"code": "insufficient_quota"}
            ),
            AIQuotaExceededError,
        ),
        (lambda r: _status_error(InternalServerError, 500, r), AIUpstreamError),
    ],
)
def test_openai_provider_translates_sdk_errors(
    make_error,
    expected: type[AIProviderError],
    mock_client: Mock,
    provider: OpenAIProvider,
    api_request: httpx.Request,
) -> None:
    error = make_error(api_request)
    mock_client.responses.create.side_effect = error

    with pytest.raises(expected) as exc_info:
        provider.generate("Test prompt")

    assert type(exc_info.value) is expected
    assert exc_info.value.__cause__ is error
    assert "secret upstream detail" not in str(exc_info.value)
    assert "secret upstream detail" not in exc_info.value.public_message
    mock_client.responses.create.assert_called_once()


def test_openai_provider_extracts_usage(
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(
        output_text="Hi",
        usage=Mock(input_tokens=10, output_tokens=5, total_tokens=15),
    )

    result = provider.generate("Test prompt")

    assert result.usage.input_tokens == 10
    assert result.usage.output_tokens == 5
    assert result.usage.total_tokens == 15


@pytest.mark.parametrize(
    "usage",
    [None, Mock(input_tokens=10, output_tokens=None, total_tokens="bad")],
)
def test_openai_provider_tolerates_missing_or_partial_usage(
    usage: object,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text="Hi", usage=usage)

    result = provider.generate("Test prompt")

    assert result.text == "Hi"
    assert result.usage.output_tokens is None
    assert result.usage.total_tokens is None


def test_openai_provider_forwards_timeout_and_retries(
    mock_openai: Mock,
) -> None:
    OpenAIProvider(
        api_key="fake-test-key",
        model="test-model",
        timeout_seconds=12.5,
        max_retries=4,
    )

    mock_openai.assert_called_once_with(
        api_key="fake-test-key", timeout=12.5, max_retries=4
    )


def test_openai_provider_recovers_after_failed_request(
    mock_openai: Mock,
    mock_client: Mock,
    provider: OpenAIProvider,
    api_request: httpx.Request,
) -> None:
    error = APIConnectionError(request=api_request)

    mock_client.responses.create.side_effect = [
        error,
        Mock(output_text="Recovered response"),
    ]

    with pytest.raises(AIConnectionError):
        provider.generate("First prompt")

    result = provider.generate("Second prompt")

    assert result.text == "Recovered response"

    assert mock_client.responses.create.call_count == 2

    mock_openai.assert_called_once()


@pytest.mark.parametrize(
    "output_text",
    ["0", "False", "A", "\nHello\n"],
)
def test_openai_provider_accepts_valid_response_boundaries(
    output_text: str,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text=output_text)

    result = provider.generate("Test prompt")

    assert result.text == output_text

    mock_client.responses.create.assert_called_once()


@pytest.mark.parametrize(
    "output_text",
    [False, [], {}, 0.0],
)
def test_openai_provider_rejects_additional_invalid_types(
    output_text: object,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.return_value = Mock(output_text=output_text)

    with pytest.raises(AIResponseError):
        provider.generate("Test prompt")

    mock_client.responses.create.assert_called_once()


def test_openai_provider_preserves_request_history_after_failure(
    mock_client: Mock,
    provider: OpenAIProvider,
    api_request: httpx.Request,
) -> None:
    error = APIConnectionError(request=api_request)

    mock_client.responses.create.side_effect = [
        error,
        Mock(output_text="Recovered response"),
    ]

    with pytest.raises(AIConnectionError) as exc_info:
        provider.generate("First prompt")

    assert exc_info.value.__cause__ is error

    result = provider.generate("Second prompt")

    assert result.text == "Recovered response"

    expected_calls = [
        call(
            model="test-model",
            input="First prompt",
            max_output_tokens=500,
            store=False,
        ),
        call(
            model="test-model",
            input="Second prompt",
            max_output_tokens=500,
            store=False,
        ),
    ]

    assert mock_client.responses.create.call_args_list == expected_calls

    assert mock_client.responses.create.call_count == 2


def test_openai_provider_isolates_instance_configuration(
    mock_openai: Mock,
) -> None:
    client_a = Mock()
    client_b = Mock()

    client_a.responses.create.return_value = Mock(output_text="Response A")

    client_b.responses.create.return_value = Mock(output_text="Response B")

    mock_openai.side_effect = [client_a, client_b]

    provider_a = OpenAIProvider(
        api_key="fake-key-a",
        model="model-a",
        max_output_tokens=100,
    )

    provider_b = OpenAIProvider(
        api_key="fake-key-b",
        model="model-b",
        max_output_tokens=2000,
    )

    result_a = provider_a.generate("Prompt A")
    result_b = provider_b.generate("Prompt B")

    assert result_a.text == "Response A"
    assert result_b.text == "Response B"

    assert provider_a._client is client_a
    assert provider_b._client is client_b

    assert provider_a._client is not provider_b._client

    client_a.responses.create.assert_called_once_with(
        model="model-a",
        input="Prompt A",
        max_output_tokens=100,
        store=False,
    )

    client_b.responses.create.assert_called_once_with(
        model="model-b",
        input="Prompt B",
        max_output_tokens=2000,
        store=False,
    )

    assert mock_openai.call_args_list == [
        call(api_key="fake-key-a", timeout=30.0, max_retries=2),
        call(api_key="fake-key-b", timeout=30.0, max_retries=2),
    ]

    assert mock_openai.call_count == 2


def test_openai_provider_initializes_after_rejected_credentials(
    mock_openai: Mock,
) -> None:
    with pytest.raises(
        ValueError,
        match="OPENAI_API_KEY is required",
    ):
        OpenAIProvider(
            api_key="   ",
            model="test-model",
        )

    mock_openai.assert_not_called()

    provider = OpenAIProvider(
        api_key="fake-valid-key",
        model="test-model",
    )

    assert isinstance(provider, OpenAIProvider)

    assert provider._client is mock_openai.return_value

    mock_openai.assert_called_once_with(
        api_key="fake-valid-key", timeout=30.0, max_retries=2
    )


def test_openai_provider_recovers_after_validation_failures(
    mock_openai: Mock,
    mock_client: Mock,
    provider: OpenAIProvider,
) -> None:
    mock_client.responses.create.side_effect = [
        Mock(output_text="   "),
        Mock(output_text=123),
        Mock(output_text="Success"),
    ]

    with pytest.raises(AIResponseError):
        provider.generate("First prompt")

    with pytest.raises(AIResponseError):
        provider.generate("Second prompt")

    result = provider.generate("Third prompt")

    assert result.text == "Success"

    assert mock_client.responses.create.call_count == 3

    mock_openai.assert_called_once()
