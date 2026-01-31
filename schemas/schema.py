from pydantic import BaseModel

class PredictionRequestModel(BaseModel):
    credit_score : int
    country : str
    gender : str
    age : int
    tenure : int
    balance : float
    num_of_products : int
    has_cr_card : int
    is_active_member : int
    estimated_salary : float
    model_version : str

    
class PredictionRequest(PredictionRequestModel):
    pass