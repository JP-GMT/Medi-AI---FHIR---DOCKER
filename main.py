import json
import requests

FHIR_BASE = "https://hapi.fhir.org/baseR4"
HEADERS = {"Accept": "application/fhir+json"}

# Replace these with the patient IDs you got from server
patient_ids = {
    "John Smith": "53621310",
    "Anna Parker": "53621311",
    "Michael Johnson": "53621313",
    "Laura Müller": "53621314",
    "David Brown": "53621316",
    "Sophia Rossi": "53621318",
    "Carlos Martin": "53621319"
}

RESOURCE_TYPES = ["Patient", "AllergyIntolerance", "Condition", "MedicationRequest", "Observation"]

def fetch_resources(patient_id, resource_type):
    if resource_type == "Patient":
        url = f"{FHIR_BASE}/Patient/{patient_id}"
    elif resource_type in ["AllergyIntolerance", "MedicationRequest"]:
        url = f"{FHIR_BASE}/{resource_type}?patient={patient_id}"
    else:  # Condition, Observation
        url = f"{FHIR_BASE}/{resource_type}?subject=Patient/{patient_id}"
    
    resp = requests.get(url, headers=HEADERS, timeout=60)
    if resp.status_code == 200:
        data = resp.json()
        # Patient returns a single resource
        if resource_type == "Patient":
            return [{"resource": data}]
        return data.get("entry", [])
    else:
        print(f"Failed to fetch {resource_type} for {patient_id}: {resp.status_code}")
        return []


for name, pid in patient_ids.items():
    print(f"\n==== {name} (Patient ID: {pid}) ====")

    # Fetch patient info
    patient_entries = fetch_resources(pid, "Patient")
    if patient_entries:
        patient = patient_entries[0]["resource"]
        given = patient.get("name", [{}])[0].get("given", [""])[0]
        family = patient.get("name", [{}])[0].get("family", "")
        gender = patient.get("gender", "")
        birthdate = patient.get("birthDate", "")
        print(f"Patient: {given} {family}, Gender: {gender}, BirthDate: {birthdate}")

    # Allergies
    allergies = fetch_resources(pid, "AllergyIntolerance")
    print(f"\nAllergies ({len(allergies)}):")
    for entry in allergies:
        res = entry["resource"]
        code = res.get("code", {}).get("text", "")
        cid = res.get("id")
        status = res.get("clinicalStatus", {}).get("coding", [{}])[0].get("code")
        print(f"  {code} (Status: {status}, ID: {cid})")

    # Conditions
    conditions = fetch_resources(pid, "Condition")
    print(f"\nConditions ({len(conditions)}):")
    for entry in conditions:
        res = entry["resource"]
        code = res.get("code", {}).get("text", "")
        cid = res.get("id")
        status = res.get("clinicalStatus", {}).get("coding", [{}])[0].get("code")
        severity = res.get("severity", {}).get("text", "")
        print(f"  {code} (Status: {status}, Severity: {severity}, ID: {cid})")

    # Medications
    meds = fetch_resources(pid, "MedicationRequest")
    print(f"\nMedications ({len(meds)}):")
    for entry in meds:
        res = entry["resource"]
        drug = res.get("medicationCodeableConcept", {}).get("text", "")
        mid = res.get("id")
        status = res.get("status")
        print(f"  {drug} (Status: {status}, ID: {mid})")

    # Observations
    obs = fetch_resources(pid, "Observation")
    print(f"\nObservations ({len(obs)}):")
    for entry in obs:
        res = entry["resource"]
        code = res.get("code", {}).get("text", "")
        value = res.get("valueQuantity", {}).get("value", "")
        unit = res.get("valueQuantity", {}).get("unit", "")
        date = res.get("effectiveDateTime", "")
        oid = res.get("id")
        print(f"  {date} | {code} = {value} {unit} (ID: {oid})")
all_results = []

for name, pid in patient_ids.items():
    patient_info = {"name": name, "id": pid, "records": {}}
    
    # Fetch data and store it in the dictionary
    patient_info["records"]["details"] = fetch_resources(pid, "Patient")
    patient_info["records"]["allergies"] = fetch_resources(pid, "AllergyIntolerance")
    patient_info["records"]["conditions"] = fetch_resources(pid, "Condition")
    patient_info["records"]["medications"] = fetch_resources(pid, "MedicationRequest")
    patient_info["records"]["observations"] = fetch_resources(pid, "Observation")
    
    all_results.append(patient_info)

# Save the data to a file inside the container
with open('patient_data.json', 'w') as f:
    json.dump(all_results, f, indent=4)

print("Data successfully saved to patient_data.json inside the container!")
