document.getElementById('batchUploadForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    const csvFile = document.getElementById('csvFile').files[0];
    const modelVersion = document.getElementById('modelVersion').value;

    if (!csvFile || !modelVersion) {
        alert('Please select both a CSV file and model version.');
        return;
    }

    const formDataFile = new FormData();
    formDataFile.append('file', csvFile);
    formDataFile.append('model_version', modelVersion);

    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('errorSection').style.display = 'none';
    document.getElementById('progressSection').style.display = 'block';

    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += Math.random() * 30;
        if (progress > 90) progress = 90;
        updateProgress(progress);
    }, 500);

    try {


        // Send file validation request to backend
        const valResponse = await fetch('/batch/predict-val', {
            method: 'POST',
            body: formDataFile
        });

        clearInterval(progressInterval);
        updateProgress(100);

        if (!valResponse.ok) {
            throw new Error('Batch processing failed');
        }

        valResult = await valResponse.json();

        if (valResult.error) {

            document.getElementById('progressSection').style.display = 'none';
            document.getElementById('errorSection').style.display = 'block';

            if (valResult.error == "validation error") {
                document.getElementById('errorMessage').textContent =
                    'Invalid Values or columns inside CSV file.';

            } else if (valResult.error == "csv error") {
                document.getElementById('errorMessage').textContent =
                    'File Type not supported: Expected CSV file.';

            } else if (valResult.error == "model version error") {
                document.getElementById('errorMessage').textContent =
                    'Invalid Model Version Choose from v1 or v2.';
            }

            return;
        }


        // Send downloadable csv file request to backend
        const downloadResponse = await fetch('/batch/predict-download', {
            method: 'POST',
            body: formDataFile
        });

        clearInterval(progressInterval);
        updateProgress(100);

        if (!downloadResponse.ok) {
            throw new Error('Batch processing failed');
        }

        downloadResult = await downloadResponse.blob();


        // Send detail request to backend
        const detailResponse = await fetch('/batch/predict-detail', {
            method: 'GET',
        });

        clearInterval(progressInterval);
        updateProgress(100);

        if (!detailResponse.ok) {
            throw new Error('Batch processing failed');
        }

        const detailResult = await detailResponse.json();
        displayResults(downloadResult, detailResult);

    } catch (error) {
        clearInterval(progressInterval);
        console.error('Error:', error);
        document.getElementById('progressSection').style.display = 'none';
        document.getElementById('errorSection').style.display = 'block';
        document.getElementById('errorMessage').textContent =
            'Error processing batch file: ' + (error.message || 'Unknown error. Please try again.');
    }
})

function updateProgress(percent) {
    const bar = document.getElementById('progressBar');
    bar.style.width = percent + '%';
    bar.textContent = Math.round(percent) + '%';
}

function displayResults(file, detail) {
    document.getElementById('progressSection').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'block';

    const totalRecords = detail.total_records || 0;
    const highRisk = detail.high_risk_count || 0;
    const lowRisk = detail.low_risk_count || 0;
    const medRisk = detail.med_risk_count || 0;
    const churnRate = totalRecords > 0 ? ((highRisk / totalRecords) * 100).toFixed(2) : 0;

    document.getElementById('totalRecords').textContent = totalRecords;
    document.getElementById('highRiskCount').textContent = highRisk;
    document.getElementById('lowRiskCount').textContent = lowRisk;
    document.getElementById('medRiskCount').textContent = medRisk;
    document.getElementById('churnRate').textContent = churnRate + '%';

    if (file) {
        const resultsBlob = new Blob([file], { type: 'text/csv' });
        const resultsUrl = URL.createObjectURL(resultsBlob);
        document.getElementById('downloadResultsBtn').href = resultsUrl;
    }

}