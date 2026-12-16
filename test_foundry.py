
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

PROJECT_ENDPOINT = (
    "https://it-helpdesk-ai-poc-resource.services.ai.azure.com/"
    "api/projects/it-helpdesk-ai-poc"
)

MODEL_DEPLOYMENT = "gpt-5-mini"


def main():
    with DefaultAzureCredential() as credential:
        with AIProjectClient(
            endpoint=PROJECT_ENDPOINT,
            credential=credential
        ) as project:
            with project.get_openai_client() as client:
                response = client.responses.create(
                    model=MODEL_DEPLOYMENT,
                    input="Reply with: GPT-5 mini connection successful."
                )

                print(response.output_text)


if __name__ == "__main__":
    main()
