import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pypdf import PdfReader

app = FastAPI(title="PDF Text Extractor API")

@app.get("/")
async def root():
    return {"message": "Welcome to the PDF Text Extractor API. Use /extract-text to upload a PDF."}

@app.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    # 1. File Validation
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    # 2. Handle empty or null file content
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    
    try:
        # Create a file-like object from the content
        pdf_file = io.BytesIO(content)
        reader = PdfReader(pdf_file)
        
        # 3. Extract Text (starting 200 characters)
        full_text = ""
        
        # Check if PDF has pages
        if len(reader.pages) == 0:
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "extracted_text": "",
                    "message": "The PDF is empty (no pages)."
                }
            )
            
        # Iterate through pages to get at least 200 characters
        for page in reader.pages:
            page_text = page.extract_text() or ""
            full_text += page_text
            if len(full_text) >= 200:
                break
        
        # Slice to exactly 200 characters
        extracted_text = full_text[:200]
        
        # 4. Handle Case where Extraction yielded no text (e.g. Scanned PDF)
        if not extracted_text.strip() and len(reader.pages) > 0:
             return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "extracted_text": "",
                    "message": "No extractable text found in the PDF (it might be a scanned image)."
                }
            )

        return {
            "success": True,
            "filename": file.filename,
            "extracted_text": extracted_text,
            "character_count": len(extracted_text)
        }
        
    except Exception as e:
        # Generic error handling for corrupted PDFs or other issues
        raise HTTPException(status_code=500, detail=f"An error occurred while processing the PDF: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
