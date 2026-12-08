# Testing

Backend tests cover health/model loading, patient validation, appointment prediction and invalid patient references. Run with:

```powershell
cd backend
pytest -q
```

Frontend production validation is run with `npm install` followed by `npm run build`. Browser and cloud deployment tests are planned for the next phase and are not claimed as complete.
