columns = [
    "RowNumber",
    "CustomerId",
    "Surname",
    "CreditScore",
    "Geography",
    "Gender",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary",
]


def list_validate(data, dataList: list):
    result = []
    for col in data:
        if col not in dataList:
            result.append(False)
        else:
            result.append(True)

    return result


def validate(data):
    col_result = list_validate(data.columns, columns)
    geo_result = list_validate(data["Geography"], ["France", "Germany", "Spain"])
    gender_result = list_validate(data["Gender"], ["Male", "Female"])
    cr_card_result = list_validate(data["HasCrCard"], [1, 0])
    active_result = list_validate(data["IsActiveMember"], [1, 0])

    if (
        (False in col_result)
        or (False in geo_result)
        or (False in gender_result)
        or (False in cr_card_result)
        or (False in active_result)
    ):
        return False

    elif (
        data["CreditScore"].min() < 300
        or data["Tenure"].min() < 0
        or data["Age"].min() < 18
        or data["NumOfProducts"].min() < 0
        or data["EstimatedSalary"].min() < 0
    ):
        return False

    elif (
        data["CreditScore"].max() > 850
        or data["Tenure"].max() > 10
        or data["NumOfProducts"].max() > 4
    ):
        return False

    return True
