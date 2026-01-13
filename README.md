# South African Smart ID Verification Pipeline (KYC)

> **Live API for extracting and validating South African Identity Documents using Computer Vision & OCR.**

## 🇿🇦 Project Context
Built to automate "Know Your Customer" (KYC) onboarding for South African financial institutions. This pipeline solves the problem of manual data entry by automatically extracting, validating, and parsing ID data from raw images.

![Demo Screenshot](demo_screenshot1.png) 
*(Add your screenshot here)*

![Demo Screenshot](demo_screenshot2.png)
## 🚀 Key Features
* **Synthetic Data Engine:** Generates POPIA-compliant synthetic ID cards to train models without violating user privacy.
* **Document Segmentation:** Uses OpenCV and Perspective Transforms to automatically crop and rectify rotated ID cards.
* **Deep Learning OCR:** Implements EasyOCR (PyTorch) for text extraction.
* **Validation Logic:** Validates ID numbers using the **Luhn Algorithm** and parses Date of Birth/Gender automatically.
* **FastAPI Microservice:** Deployed as an async REST API ready for integration.

## 🛠 Tech Stack
* **Language:** Python 3.11
* **ML/CV:** PyTorch, EasyOCR, OpenCV, Albumentations
* **Backend:** FastAPI, Uvicorn
* **Data:** Faker, Pillow (Synthetic Generation)

## ⚡ How to Run
1. **Clone the repo**
   ```bash
   git clone [https://github.com/yourusername/sa-id-kyc.git](https://github.com/yourusername/sa-id-kyc.git)

## Deployment
## 🐳 Docker Support
The application is fully containerized for easy deployment.

**Build:**
`docker build -t kyc-app .`

**Run:**
`docker run -p 8000:8000 kyc-app`