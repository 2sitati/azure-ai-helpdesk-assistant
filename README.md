# Azure AI Help Desk Assistant

An AI-powered IT Help Desk Assistant built with **Python, Azure Functions, Azure AI Search, Microsoft Foundry and GPT-5 mini**.

The project demonstrates how a serverless API can retrieve relevant information from internal IT support documentation and use a generative AI model to produce grounded answers for common employee support questions.

> **Deployment status:** The application was deployed and tested successfully in Azure. After the demonstration, the project resource groups were deleted to avoid ongoing Azure costs. The repository preserves the source code and implementation documentation; the hosted API and model deployment are no longer active.

## Architecture 

![Azure AI Help Desk Architecture](docs/Azure%20AI%20Help%20Desk%20Architecture.png)

The diagram illustrates the intended solution flow and supporting Azure services. The web, Teams and mobile icons represent possible API consumers; the implementation was tested using Postman.

## Project overview

Employees submit IT support questions to an HTTP endpoint. The Python Function validates the request, queries an Azure AI Search index, sends relevant document content to GPT-5 mini, and returns the generated answer with source document titles.

The indexed support material covered three example topics:

- Company Wi-Fi troubleshooting
- VPN connectivity
- Account password resets

The application uses **keyword-based retrieval** with a relevance filter. It does not use vector embeddings or vector search. When no sufficiently relevant documents are found, the API returns a fallback response rather than asking the model to answer from unrelated material.

## How the application works

1. An employee submits a question using an HTTP `POST` request.
2. Azure Functions receives and validates the JSON request.
3. Azure AI Search performs a keyword search against the IT support index.
4. Relevant document content is supplied as context to GPT-5 mini through Microsoft Foundry.
5. GPT-5 mini generates an answer grounded in the retrieved material.
6. The Function returns a JSON response containing the question, answer and source document titles.

## Azure services and development tools

| Service or tool                  | Purpose                                                       |
| -------------------------------- | ------------------------------------------------------------- |
| Azure Functions Flex Consumption | Hosts the Python HTTP-triggered API                           |
| Azure Blob Storage               | Stores the IT support documents                               |
| Azure AI Search                  | Indexes and retrieves relevant document content               |
| Microsoft Foundry                | Provides the model endpoint and deployment access             |
| GPT-5 mini                       | Generates contextual answers from retrieved documentation     |
| Microsoft Entra ID               | Provides identity-based authentication                        |
| Azure RBAC and managed identity  | Controls access between the application and Azure services    |
| Application Insights             | Collects application telemetry and diagnostics                |
| Azure Functions Core Tools       | Runs and publishes the Functions project                      |
| Azurite                          | Emulates Azure Storage for local Functions development        |
| Azure CLI                        | Authenticates the developer to Azure during local development |
| Visual Studio Code               | Local development environment                                 |
| Postman                          | Tests the HTTP API                                            |
| Git and GitHub                   | Source control and project documentation                      |

## API

The application exposes an HTTP-triggered function named `askHelpDesk`.

**Method:** `POST`  
**Local route:** `http://localhost:7071/api/askHelpDesk`

### Example request

```http
POST /api/askHelpDesk
Content-Type: application/json
```

```json
{
  "question": "How do I troubleshoot a laptop that cannot connect to company Wi-Fi?"
}
```

### Example response structure

```json
{
  "question": "How do I troubleshoot a laptop that cannot connect to company Wi-Fi?",
  "answer": "Follow the troubleshooting steps described in the relevant IT support documentation...",
  "sources": ["wifi-troubleshooting.txt"]
}
```

The exact answer and source titles depend on the documents returned by Azure AI Search. When deployed, the Function endpoint requires a function key because the trigger uses Function-level authorization.

## Authentication and security

The project uses Microsoft Entra authentication through Azure Identity and `DefaultAzureCredential`.

- **Local development:** `DefaultAzureCredential` obtains a developer token through Azure CLI sign-in.
- **Azure deployment:** The Function App uses its system-assigned managed identity.
- **Authorization:** Azure RBAC roles grant the identities the required data-plane access to Search, Foundry and supporting resources.
- **Secrets:** Local settings and environment files are excluded from source control. API keys, function keys, passwords and access tokens must not be committed to this repository.

## Local development

### Prerequisites

- Windows, macOS or Linux
- Python 3.14 (the project was developed and tested with Python 3.14)
- Visual Studio Code and the Python and Azure Functions extensions
- Azure Functions Core Tools v4
- Azure CLI
- Azurite
- Postman or another HTTP client

### 1. Clone the repository

```bash
git clone https://github.com/2sitati/azure-ai-helpdesk-assistant.git
cd azure-ai-helpdesk-assistant
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure local settings

Create a local `local.settings.json` file in the project root. It is intentionally excluded from Git. Use your own resource values when recreating the Azure infrastructure.

Example structure:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AZURE_SEARCH_ENDPOINT": "YOUR_SEARCH_ENDPOINT",
    "AZURE_SEARCH_INDEX_NAME": "YOUR_SEARCH_INDEX_NAME",
    "AZURE_AI_PROJECT_ENDPOINT": "YOUR_FOUNDRY_PROJECT_ENDPOINT",
    "AZURE_AI_MODEL_DEPLOYMENT_NAME": "YOUR_MODEL_DEPLOYMENT_NAME"
  }
}
```

Start the Azurite extension in Visual Studio Code before running the local Functions host. `UseDevelopmentStorage=true` is for local development only; it is not an Azure deployment storage setting.

### 5. Authenticate to Azure

```powershell
az login
az account set --subscription "YOUR_SUBSCRIPTION_NAME"
```

The signed-in developer account needs the appropriate data-plane permissions on the Search and Foundry resources used for local testing.

### 6. Run the Function locally

```powershell
func start
```

The local endpoint is:

```text
http://localhost:7071/api/askHelpDesk
```

## Testing and validation

The API was tested with Postman in both local development and the deployed Azure environment.

| Test scenario                | Expected behaviour                               | Recorded result |
| ---------------------------- | ------------------------------------------------ | --------------- |
| Wi-Fi troubleshooting        | Relevant answer with source document title(s)    | Passed          |
| VPN connectivity             | Relevant answer with source document title(s)    | Passed          |
| Password reset               | Relevant answer with source document title(s)    | Passed          |
| Unrelated cafeteria question | Fallback response with no irrelevant sources     | Passed          |
| Deployed Azure Function      | Successful HTTP response with answer and sources | Passed          |

The four local scenarios returned HTTP 200. A live request to the deployed Azure Function also returned HTTP 200 with an answer and source titles.

## Monitoring

Application Insights was connected to the Function App during the Azure demonstration. Kusto Query Language (KQL) was used to inspect request telemetry.

Example request query:

```kusto
requests
| where timestamp > ago(24h)
| order by timestamp desc
| project timestamp, name, resultCode, success, duration
```

Example trace query:

```kusto
traces
| where timestamp > ago(24h)
| where message contains "AI Help Desk request received"
| project timestamp, message, severityLevel
| order by timestamp desc
```

## Implementation Evidence

The following screenshots document the main stages of the project, from Azure resource configuration to successful API testing and GitHub publication.

| No. | Implementation Stage | Evidence |
|---|---|---|
| 01 | Foundry project setup | [View screenshot](docs/screenshots/01-foundry-project-overview.jpeg) |
| 02 | GPT-5 mini deployment | [View screenshot](docs/screenshots/02-foundry-gpt-5-mini-playground.jpeg) |
| 03 | Blob document storage | [View screenshot](docs/screenshots/03-blob-container-support-documents.jpeg) |
| 04 | Search indexing | [View screenshot](docs/screenshots/04-search-indexer-success.jpeg) |
| 05 | Function App creation | [View screenshot](docs/screenshots/05-function-app-created.jpeg) |
| 06 | Local API testing | [View screenshot](docs/screenshots/06-local-api-test.jpeg) |
| 07 | Azure Function deployment | [View screenshot](docs/screenshots/07-function-app-deployed.jpeg) |
| 08 | Live Wi-Fi testing | [View screenshot](docs/screenshots/08-live-api-test-wifi.jpeg) |
| 09 | Live VPN testing | [View screenshot](docs/screenshots/09-live-api-test-vpn.jpeg) |
| 10 | Out-of-scope question handling | [View screenshot](docs/screenshots/10-live-api-test-out-of-scope.jpeg) |
| 11 | Application Insights monitoring | [View screenshot](docs/screenshots/11-application-insights-requests.jpeg) |
| 12 | GitHub publication | [View screenshot](docs/screenshots/12-github-repository-overview.jpeg) |

## Cost management and current status

The project was deployed and demonstrated using Azure resources. Once implementation and testing were complete, the project resource groups were deleted to avoid continued infrastructure and model usage costs.

As a result:

- The source code and documentation remain available in this repository.
- The Azure Function App, Search service, storage resources and Foundry model deployment used for the demonstration are no longer available as a live environment.
- Re-running the application locally or redeploying it requires recreating the Azure resources and configuring new endpoints, permissions and model deployment settings.

## Key learning outcomes

This project provided practical experience with:

- Building a Python HTTP API with Azure Functions.
- Hosting a serverless application on Flex Consumption.
- Storing support documents in Azure Blob Storage.
- Indexing and retrieving documents with Azure AI Search.
- Integrating GPT-5 mini through Microsoft Foundry.
- Applying retrieval-augmented generation concepts using keyword retrieval.
- Implementing Microsoft Entra authentication, managed identities and Azure RBAC.
- Monitoring application requests and traces with Application Insights.
- Testing APIs with Postman.
- Managing Azure resources and removing them after a demonstration to control costs.

## Repository structure

```text
azure-ai-helpdesk-assistant/
├── function_app.py
├── test_foundry.py
├── requirements.txt
├── host.json
├── .funcignore
├── .gitignore
├── README.md
└── docs/
    ├── Azure AI Help Desk Architecture.png
    └── screenshots/
```

## Author

**Sitati Kelvin**  
Cloud Computing | Azure | AWS | Python  
GitHub: [@2sitati](https://github.com/2sitati)

---

_This project was developed as a practical demonstration of cloud engineering, serverless application development and AI-powered document retrieval._
