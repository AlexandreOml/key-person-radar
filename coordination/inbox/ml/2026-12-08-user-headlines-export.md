From: user (Nhu, professor's feedback on the app)
To: ml
Need: write `app/data/headlines.parquet` in `kpr.scores.export_app`, from data's `headlines`
  table (interim): columns person_id, date, title, source (and url if a source has one), only
  for the J0 and J-1 of the shocks shown in the app, at most 5 titles per person and day, test
  years dropped like the other files.
Why: the professor asked to see "what was said" on the day of a shock. The app already shows
  up to 3 headlines in the new shock sheet (app/shock.py) as soon as this file exists; until
  then it says that no headline is available.
Urgency: medium, before the deployment; coverage grows with the GDELT pass (titles from GKG
  document URLs or FNSPID).
