from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, List

required_framework = ["sklearn", "pytorch", "tensorflow", "xgboost"]

class Model_Registry(BaseModel):
    name: str
    version: str
    accuracy: float
    framework: str
    description: Optional[str]

model_store: Dict[str, List["Model_Registry"]] = {}

app = FastAPI()

@app.post("/model")
def add_model(model: Model_Registry):
    if model.framework not in required_framework:
        raise HTTPException(status_code=400, detail="Unsupported framework")
    if not (0 <= model.accuracy <= 1):
        raise HTTPException(status_code=400, detail="Accuracy must be between 0 and 1")
    if model.name not in model_store:
        model_store[model.name] = []
    model_store[model.name].append(model)
    return model

@app.get("/model/{name}")
def get_model(name: str):
    if name not in model_store:
        raise HTTPException(status_code=404, detail="Model not found")
    return model_store[name]

@app.delete("/model/{name}/{version}")
def delete_model(name: str, version: str):
    if name not in model_store:
        raise HTTPException(status_code=404, detail="Model not found")
    model_list = model_store[name]
    for model in model_list:
        if model.version == version:
            model_list.remove(model)
            return {"detail": "Model deleted"}
    raise HTTPException(status_code=404, detail="Model version not found")

@app.get("/models")
def list_models(framework: str = Query(default=None)):
    all_models = []
    for versions in model_store.values():
        all_models.extend(versions)
    if framework:
        all_models = [model for model in all_models if model.framework == framework]
    return all_models