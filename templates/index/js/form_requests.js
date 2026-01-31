document.getElementById('predictionForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    const formData = new FormData(this);
    const formValues = Object.fromEntries(formData);

    const data = {
        credit_score: parseInt(formValues.creditScore),
        country: formValues.country,
        gender: formValues.gender,
        age: parseInt(formValues.age),
        tenure: parseInt(formValues.tenure),
        balance: parseFloat(formValues.balance),
        num_of_products: parseInt(formValues.numProducts),
        has_cr_card: parseInt(formValues.hasCard),
        is_active_member: parseInt(formValues.isActive),
        estimated_salary: parseFloat(formValues.salary),
        model_version: formValues.modelVersion
    };

    try {
        const response = await fetch('/form/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        const probability = result.probability;
        const riskLevel = result.attrition;

        let riskLevelstr = null;
        let riskBadgeClass = null;
        let recommendation = null;

        if (riskLevel == 0) {
            riskLevelstr = "Low Risk";
            riskBadgeClass = "bg-success"
            recommendation = "Customer appears to be satisfied and stable."

        } else if (riskLevel == 1) {
            riskLevelstr = "Medium Risk";
            riskBadgeClass = "bg-primary"
            recommendation = "Monitor customer activities accross all services."

        } else if (riskLevel == 2) {
            riskLevelstr = "High Risk";
            riskBadgeClass = "bg-danger"
            recommendation = "Consider retention strategies for this customer."
        }


        document.getElementById('riskLevel').textContent = riskLevelstr;
        document.getElementById('riskLevel').className = `badge ${riskBadgeClass}`;
        document.getElementById('probability').textContent = `${probability}`;
        document.getElementById('recommendation').textContent = recommendation
        document.getElementById('resultsSection').style.display = 'block';

    } catch (error) {
        console.error('Error:', error);
        alert('Error submitting prediction. Please try again.');
    }
});