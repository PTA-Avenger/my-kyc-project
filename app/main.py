from fastapi import FastAPI, UploadFile, File, HTTPException
from app.kyc_engine import KYCPipeline

app = FastAPI(
    title="Sybrin Internship KYC Demo",
    description="Automated South African ID Verification Pipeline",
    version="1.0"
)

@app.get("/")
def home():
    return {"message": "KYC Pipeline is Online. Go to /docs to test it."}

@app.post("/verify")
async def verify_id_document(file: UploadFile = File(...)):
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only JPEG/PNG allowed.")
    
    # Read file
    contents = await file.read()
    
    # Run Pipeline
    try:
        result = KYCPipeline.process_image(contents)
        
        if result["id_number"]:
            return {
                "status": "success",
                "message": "Valid South African ID detected.",
                "data": result
            }
        else:
            return {
                "status": "partial_success",
                "message": "Image processed, but no valid ID number found. Try a clearer photo.",
                "debug_data": result
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))