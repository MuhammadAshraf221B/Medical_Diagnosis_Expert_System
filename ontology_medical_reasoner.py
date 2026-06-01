from rdflib import Graph, Namespace
from collections import defaultdict

# LOAD ONTOLOGY

g = Graph()
g.parse("medical_ontology_new.ttl", format="turtle")

EX = Namespace("http://www.example.org/mdes#")

print("Ontology Loaded Successfully")
print("Triples:", len(g))


# SPARQL QUERIES (RETRIEVAL LAYER)

PREFIX = "PREFIX : <http://www.example.org/mdes#>"

QUERY_ALL_PATIENTS = PREFIX + """
SELECT ?p WHERE {
    ?p a :Patient .
}
"""

QUERY_DIAGNOSES = PREFIX + """
SELECT ?p ?dx WHERE {
    ?p :hasDiagnosis ?dx .
}
"""

QUERY_SYMPTOMS = PREFIX + """
SELECT ?p ?s WHERE {
    ?p :hasSymptom ?s .
}
"""


# EXTRACT DATA FROM ONTOLOGY

def extract_symptoms(graph):

    facts = defaultdict(list)

    for p, _, s in graph.triples((None, EX.hasSymptom, None)):
        patient = str(p).split("#")[-1]
        symptom = str(s).split("#")[-1]
        facts[patient].append(symptom)

    return facts


def extract_diagnoses(graph):

    diagnoses = defaultdict(list)

    for p, _, dx in graph.triples((None, EX.hasDiagnosis, None)):
        patient = str(p).split("#")[-1]
        diagnosis = str(dx).split("#")[-1]
        diagnoses[patient].append(diagnosis)

    return diagnoses


symptoms_facts = extract_symptoms(g)
diagnosis_facts = extract_diagnoses(g)


# FORWARD CHAINING RULES

rules = [

    # Pneumonia
    {
        "name": "Pneumonia_Classic",
        "if": ["Symptom_Fever", "Symptom_Cough", "Symptom_Dyspnea"],
        "then": "Pneumonia_Suspected"
    },
    {
        "name": "Pneumonia_Possible",
        "if": ["Symptom_Fever", "Symptom_Cough"],
        "then": "Pneumonia_Possible"
    },

    # Neuro
    {
        "name": "Meningitis_Classic",
        "if": ["Symptom_Headache", "Symptom_NeckStiffness", "Symptom_Fever"],
        "then": "Meningitis_Suspected"
    },
    {
        "name": "Neuro_Emergency",
        "if": ["Symptom_SevereHeadache", "Symptom_NeckStiffness"],
        "then": "Neurological_Emergency"
    },

    # Cardiac
    {
        "name": "Cardiac_Risk",
        "if": ["Symptom_ChestPain", "Symptom_Palpitations"],
        "then": "Cardiac_Risk"
    },

    # Diabetes
    {
        "name": "Diabetes_Risk",
        "if": ["Symptom_Polyuria", "Symptom_Polydipsia"],
        "then": "Diabetes_Risk"
    },

    # GI
    {
        "name": "GI_Disorder",
        "if": ["Symptom_Nausea", "Symptom_EpigastricPain"],
        "then": "Gastrointestinal_Disorder"
    },

    # Systemic
    {
        "name": "Systemic_Infection",
        "if": ["Symptom_Fever", "Symptom_Dyspnea"],
        "then": "Systemic_Infection_Risk"
    }
]

# KNOWLEDGE BASE FOR INFERENCE

inferred = defaultdict(list)
reasoning_trace = []


# FORWARD CHAINING ENGINE

def forward_chaining():

    changed = True

    while changed:
        changed = False

        for patient, symptoms in symptoms_facts.items():

            for rule in rules:

                if all(cond in symptoms for cond in rule["if"]):

                    if rule["then"] not in inferred[patient]:

                        inferred[patient].append(rule["then"])

                        reasoning_trace.append(
                            f"{rule['name']} fired for {patient} => {rule['then']}"
                        )

                        changed = True


# SPARQL RESULT DISPLAY

def show_sparql_results():

    print("\n===== ALL PATIENTS (SPARQL) =====")

    for row in g.query(QUERY_ALL_PATIENTS):
        print("-", str(row[0]).split("#")[-1])

    print("\n===== EXISTING DIAGNOSES =====")

    for row in g.query(QUERY_DIAGNOSES):
        p = str(row[0]).split("#")[-1]
        dx = str(row[1]).split("#")[-1]
        print(f"{p} -> {dx}")


# FINAL REPORT

def print_results():

    print("\n========================")
    print("FORWARD CHAINING RESULTS")
    print("========================")

    for p, res in inferred.items():
        print(f"{p} => {res}")

    print("\n========================")
    print("REASONING TRACE")
    print("========================")

    for r in reasoning_trace:
        print(r)


# FULL SYSTEM RUN

show_sparql_results()

forward_chaining()
print_results()