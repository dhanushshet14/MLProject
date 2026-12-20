# Student Exam Performance Prediction

A Flask application that predicts a student's mathematics score from demographic information, test-preparation status, and reading and writing scores. The project includes a saved preprocessing pipeline and trained model, a browser-based prediction form, and instructions for building and publishing a Docker image to Azure Container Registry (ACR).

## What the application does

- Presents a home page at `/`.
- Presents a prediction form at `/predictdata`.
- Encodes categorical inputs and scales features using the saved preprocessor in `artifacts/preprocessor.pkl`.
- Uses the saved model in `artifacts/model.pkl` to predict `math_score`.

The application uses the checked-in model artifacts for predictions; it does not train a model when it starts.

## Project structure

```text
.
├── application.py                 # Flask application and routes
├── Dockerfile                      # Container image definition
├── .dockerignore                   # Files excluded from Docker build context
├── requirements.txt                # Python dependencies
├── artifacts/
│   ├── model.pkl                   # Trained regression model
│   └── preprocessor.pkl            # Fitted feature preprocessor
├── notebook/
│   └── data/stud.csv               # Source training dataset
├── src/
│   ├── components/
│   │   ├── data_ingestion.py       # Data split and training pipeline entry point
│   │   ├── data_transformation.py  # Feature preprocessing
│   │   └── model_trainer.py        # Model selection and training
│   ├── pipeline/
│   │   └── predict_pipeline.py     # Loads artifacts and predicts
│   ├── exception.py
│   ├── logger.py
│   └── utils.py
└── templates/
    ├── home.html                   # Prediction form
    └── index.html                  # Home page
```

## Run locally on Windows

Use **PowerShell** from the repository root. Python 3.13 is used by the Docker image; if you use a different Python version, ensure it is compatible with the installed dependencies and the saved model artifacts.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python application.py
```

If PowerShell blocks activation, allow it for the current terminal only, then activate the environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open [http://localhost:5000](http://localhost:5000). The app listens on port `5000` and binds to `0.0.0.0`, which also allows Docker to expose it outside the container.

The prediction form accepts gender, race/ethnicity, parental education, lunch type, test-preparation status, and reading/writing scores. The model's prediction is the mathematics score.

## Train the model

The training pipeline reads `notebook/data/stud.csv`, creates train/test splits and preprocessing artifacts, and trains/evaluates candidate regression models:

```powershell
python -m src.components.data_ingestion
```

**Portability note:** `src/components/data_ingestion.py` currently reads the dataset from the hard-coded path `C:/D drive/MLproject/notebook/data/stud.csv`. On another computer or in a different checkout location, update that path to point to the local `notebook/data/stud.csv` before running training. Training writes generated data and model artifacts under `artifacts/`, including `model.pkl` and `preprocessor.pkl`.

## Build and run with Docker

Install Docker Desktop for Windows, start it, and use its Linux-container engine (typically through WSL 2). Open a new PowerShell terminal after installation and verify that the Docker CLI and engine are available:

```powershell
docker --version
docker info
```

If PowerShell reports that `docker` is not recognized, Docker Desktop's CLI is not available on the current `PATH`. Start or repair Docker Desktop, reopen the terminal, and retry. A Python virtual environment does not install Docker.

Build the image from the repository root and start the web app:

```powershell
docker build --tag student-performance-prediction:local .
docker run --rm --name student-performance-prediction -p 5000:5000 student-performance-prediction:local
```

Visit [http://localhost:5000](http://localhost:5000). Stop the container with **Ctrl+C**. To list local images:

```powershell
docker images
```

## Publish the image to Azure Container Registry

These commands create an Azure resource group and a Basic-tier ACR, then build and push the image. Run them in **PowerShell**, from the repository root. You need an Azure subscription, Azure CLI, Docker Desktop running, and permission to create the resource group/registry and push images (for example, the `AcrPush` role on an existing registry).

### 1. Sign in and select a subscription

```powershell
az login
az account show --output table
```

If you have more than one subscription, select the one to use:

```powershell
az account set --subscription "<subscription-id-or-name>"
```

### 2. Create a resource group and registry

ACR names must be globally unique, lowercase letters and numbers only, and 5–50 characters long. The following generates a candidate name; if Azure reports it is already taken, change the suffix and retry.

```powershell
$resourceGroup = "rg-student-performance"
$location = "eastus"
$acrName = "mlproject$(Get-Random -Minimum 10000 -Maximum 99999)"

az group create --name $resourceGroup --location $location
az acr create --resource-group $resourceGroup --name $acrName --sku Basic --admin-enabled false
```

Keep the `$acrName` value in this PowerShell session; it is needed by the next commands. If you already have an ACR, set `$acrName` to its name and skip registry creation.

### 3. Build, sign in, and push

```powershell
$loginServer = az acr show --name $acrName --query loginServer --output tsv
az acr login --name $acrName

$imageName = "student-performance-prediction"
$imageTag = "v1"
$imageRef = "${loginServer}/${imageName}:${imageTag}"

docker build --tag $imageRef .
docker push $imageRef
```

Confirm that the image was uploaded:

```powershell
az acr repository list --name $acrName --output table
az acr repository show-tags --name $acrName --repository $imageName --output table
```

The pushed image reference will look like:

```text
<registry-name>.azurecr.io/student-performance-prediction:v1
```

You can pull and run the registry image locally:

```powershell
docker pull $imageRef
docker run --rm -p 5000:5000 $imageRef
```

Pushing to ACR stores the image; it does not deploy or run it in Azure. To serve it remotely, configure an Azure service such as Azure Container Apps or Azure App Service to pull this image and expose the application port (`5000`).

## GitHub Actions deployment

The workflow in `.github/workflows/main_gempriceprediction.yml` is triggered by pushes to the `main` branch or a manual dispatch. It deploys the application package to the configured Azure Web App using a GitHub Actions secret named `AZUREAPPSERVICE_PUBLISHPROFILE_EF40C19E11A74CEE82A21D995823CCCF`.

This workflow is separate from the manual Docker-to-ACR commands above: it does not build or push a container image.

## Notes

- The Python dependencies in `requirements.txt` are not version-pinned. For reproducible deployments, pin and test dependency versions alongside the versions used to create the pickle artifacts.
- Pickled scikit-learn models can be incompatible across dependency versions. If loading the saved artifacts fails, use compatible package versions or regenerate the artifacts in the target environment.
- The Flask development server is used by `application.py`; configure a production WSGI server and appropriate Azure settings before using the app for production workloads.
