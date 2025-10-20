"""
=== Purpose ===

In this lab, you will mine logical rules in the Knowledge Base, and use those mined rules to predict new facts.
Mine the rules with body of length 1 or 2, e.g.:

    spouse(x, y) => spouse(y, x) (Body length = 1)
    sibling(x, y) && father(x, z) => father(y, z) (Body length = 2)


The knowledge base consists of facts about characters from Game of Thrones, in the following format:

    Jon_Snow TAB sibling TAB Rob_Stark

These facts are loaded in an object of class KnowledgeBase:

    kb = KnowledgeBase(factsFile)
    
For each subject and relation you can retrieve set of objects:

    objects = kb.facts[entity][relation]
    
For each relation, you can also retrieve the set of entities which are subject or object of this relation in one or more facts:

    relation_subjects = kb.relations_subj[relation]
    relation_objects = kb.relations_obj[relation]

Alex spouse Marta
Alex father John
John spouse Lili

relation_subjects[spouse] --> [Alex, John]
Once you have mined the rules, they are used for predicting new facts.
We provide the class FactPredictor that creates a model from the list of rules.
The predict() method predicts facts using the list of rules.

=== Provided Data ===

We provide:

1. a preprocessed version of the Knowledge base consisting of facts about characters in Game of Thrones.
2. a template for your code, mine_rules.py
3. utils.py with evaluate() function to evaluate your approach against given knowledge base.

=== Task ===

Your task is to complete the functions mine_rules() and compute_metrics() in this file.
mine_rules receives a KnowledgeBase object (described above) as input.
The function shall return a list of mined rules, and can use the compute_metrics subfunction. compute_metrics takes a KnowledgeBase and a Rule object as input, and returns a list of metrics (of your choice to implement).

The mined rules should be Rule objects, and their atoms shall contain abstract ('x', 'y', ...) variables.

Note that the code is largely un-optimized. You are welcome to modify the architecture of mine_rules, as well as some utility functions (such as get_possible_bindings or generate_rules).

The lab will be graded by the F2 score, which gives higher weight to recall.


=== Development ===

You can evaluate your approach by running evaluate() function using the provided file with facts (facts_GoT.tsv) and the file that contains the facts that were predicted using your approach (results.tsv).


=== Submission ===

1. Take your code, any necessary resources to run the code, and the output of your code (2 files:rules and predicted facts) on the dataset
2. ZIP these files in a file called firstName_lastName.zip
3. submit it here before the deadline announced during the lab:

https://mega.nz/filerequest/A9ux2fBMLu8

=== Contact ===

Don't hesitate to ask your questions by sending an email to: 
Samy Haffoudhi <samy.haffoudhi@telecom-paris.fr>, 

"""
from itertools import product
from utils import *

# input file
kb_file = "facts_GoT.tsv"

# output files
mined_rules_file = "mined_rules.tsv"
predicted_facts_file = "results.tsv"

def compute_metrics(rule,kb):
    """
    Input is a rule (with abstract variables) and the KB
    A binding is a mapping of the abstract variables to entities from the KB
    Ex: for the rule spouse(x,y) --> spouse(y,x), a possible binding is {x: Jon Snow, y: Cersei Lannister}
    
    get_possible_bindings outputs all possible bindings for the input rule (using the kb entities)
    holds_body_bindings gives all bindings which make the rule body hold
    holds_bindings gives all bindings which make the rule hold
    
    Use these elements as a basis to compute metrics such as support or confidence (in an efficient way)
    """
    bindings = get_possible_bindings(rule, kb) #build all possible bindings for these abstract variables

    holds_body_bindings = [binding for binding in bindings if rule.holds_body(kb,binding)] 
    holds_bindings = [binding for binding in holds_body_bindings if rule.holds(kb,binding)]

    #VEDERE se applicare la pca qua, probbailmente si 

    #support
    support = len(holds_bindings)

    # Standard confidence
    standard_confidence = (len(holds_bindings) / len(holds_body_bindings) 
                          if holds_body_bindings else 0)
    
    # PCA confidence
    head_rel = rule.head.relation
    subj_var = rule.head.subject
    obj_var = rule.head.obj
    
    pca_denominator = 0
    pca_numerator = 0
    
    for b in holds_body_bindings:
        subj = b[subj_var]
        obj = b[obj_var]
        
        # Controlla se (subj, head_rel) esiste nel KB
        # Se esiste, il KB è "completo" per questa coppia soggetto-relazione
        if head_rel in kb.facts.get(subj, {}):
            pca_denominator += 1
            
            # Se il binding è anche nei holds_bindings, contiamo il numeratore
            if b in holds_bindings:
                pca_numerator += 1
    
    pca_confidence = (pca_numerator / pca_denominator 
                      if pca_denominator > 0 else 0)
    
    metrics = [support, standard_confidence, pca_confidence]
    return metrics

def generate_rules(kb, max_body_length=2):
    """
    Generates a list of candidate rules from the knowledge base
    We stick to rules with body length of 1 or 2
    """

    #importante farlo ottimizzato 
    rules = []
    relations = list(kb.relations_subj.keys())
    
    # Body length 1: r1(x,y) => r2(x,y) ===
    for head_rel in relations:
        for body_rel in relations:
            # Versione 1: stesse variabili
            rule = Rule(
                head_atom=Atom(rel=head_rel, subject='x', obj='y'),
                body=[Atom(rel=body_rel, subject='x', obj='y')]
            )
            rules.append(rule)
            
            # Versione 2: variabili scambiate (simmetria)
            if head_rel != body_rel:  # Evita r(x,y) => r(y,x) che è troppo specifico
                rule = Rule(
                    head_atom=Atom(rel=head_rel, subject='y', obj='x'),
                    body=[Atom(rel=body_rel, subject='x', obj='y')]
                )
                rules.append(rule)
    
    # Body length 2: r1(x,y) && r2(y,z) => r3(x,z) ===
    if max_body_length == 2:
        for head_rel in relations:
            for body_rel1 in relations:
                for body_rel2 in relations:
                    # Pattern 1: r1(x,y) && r2(y,z) => r3(x,z)
                    rule = Rule(
                        head_atom=Atom(rel=head_rel, subject='x', obj='z'),
                        body=[
                            Atom(rel=body_rel1, subject='x', obj='y'),
                            Atom(rel=body_rel2, subject='y', obj='z')
                        ]
                    )
                    rules.append(rule)
                    
                    # Pattern 2: r1(x,y) && r2(x,z) => r3(y,z)
                    rule = Rule(
                        head_atom=Atom(rel=head_rel, subject='y', obj='z'),
                        body=[
                            Atom(rel=body_rel1, subject='x', obj='y'),
                            Atom(rel=body_rel2, subject='x', obj='z')
                        ]
                    )
                    rules.append(rule)
    
    return rules

def is_specialization(rule1, rule2):
    """
    Verifica se rule1 è una specializzazione di rule2.
    rule1 è specializzazione di rule2 se:
    - Stesso head
    - Body di rule1 contiene body di rule2 + altri atomi
    """
    # Stesso head
    if not (rule1.head.relation == rule2.head.relation and
            rule1.head.subject == rule2.head.subject and
            rule1.head.obj == rule2.head.obj):
        return False
    
    # rule1 ha più atomi nel body
    if len(rule1.body) <= len(rule2.body):
        return False
    
    # Il body di rule2 deve essere un subset del body di rule1
    # (semplificato: controlla se tutti gli atomi di rule2 sono in rule1)
    rule2_atoms_str = {atom.to_string() for atom in rule2.body}
    rule1_atoms_str = {atom.to_string() for atom in rule1.body}
    
    return rule2_atoms_str.issubset(rule1_atoms_str)


def mine_rules(kb):
    """
    Builds a set of rules, computes metrics and uses the metrics to select rules.
    Metrics can also be used to generate new rules (using specialization operators)
    This architecture can be largely modified
    
    """
    mined_rules = []
    
    #proviamo ad applicare l'algoritmo amie, prunando 
    #1. se le rules > 2 atoms 
    #2. se support > treshold (da definire)
    #3. se hanno una rule equivalente 
    #4. specializzazioni di regole perfette 
    #5. regole ridondanti (la stessa)
    #6. tautologie (r(x,y) => r(x,y))
    #decidiamo che una regola è buona se support > treshold and pca conf > threshold (da definire i threshold)
    
    # === CONFIGURAZIONE === cambiarli alzando sempre di più, va trovato treshold giusto 
    MAX_RULE_LENGTH = 2
    MIN_SUPPORT = 10  # Abbastanza basso per iniziare
    MIN_PCA_CONF = 0.5
    
    mined_rules = []
    seen_rules = set()  # Per evitare duplicati
    perfect_rules = []  # Regole con PCA conf = 1.0
    
    # === STEP 1: Genera candidate rules ===
    candidate_rules = generate_rules(kb, MAX_RULE_LENGTH)
    print(f"[INFO] Candidate rules generated: {len(candidate_rules)}")
    
    # === STEP 2: Filter e pruning ===
    for i, rule in enumerate(candidate_rules):
        if (i + 1) % 1000 == 0:
            print(f"[INFO] Processing rule {i + 1}/{len(candidate_rules)}...")
        
        try:
            metrics = compute_metrics(rule, kb)
            support, std_conf, pca_conf = metrics
            
            # Pruning 1: Support threshold
            if support < MIN_SUPPORT:
                continue
            
            # Pruning 2: PCA confidence threshold
            if pca_conf < MIN_PCA_CONF:
                continue
            
            # Pruning 3: Evita duplicati
            rule_str = rule.to_string
            if rule_str in seen_rules:
                continue
            seen_rules.add(rule_str)
            
            # Pruning 4: Salta specializzazioni di regole perfette
            is_spec_of_perfect = False
            for perfect_rule in perfect_rules:
                if is_specialization(rule, perfect_rule):
                    is_spec_of_perfect = True
                    break
            
            if is_spec_of_perfect:
                continue
            
            # === STEP 5: Aggiungi alla lista ===
            mined_rules.append(rule)
            
            # Traccia regole perfette
            if pca_conf == 1.0:
                perfect_rules.append(rule)
            
            print(f"✓ Rule #{len(mined_rules)}: {rule.to_string}")
            print(f"  Support={support}, StdConf={std_conf:.3f}, PCAConf={pca_conf:.3f}")
        
        except Exception as e:
            # Salta regole invalide (es. dangling variables)
            continue
    
    # === STEP 6: Scrivi su file ===
    with open(mined_rules_file, 'w', encoding='utf-8') as output:
        for r in mined_rules:
            output.write(r.to_string + "\n")
    
    print(f"\n[SUMMARY] Total rules mined: {len(mined_rules)}")
    print(f"[SUMMARY] Perfect rules (PCA conf = 1.0): {len(perfect_rules)}")
    return mined_rules

def run():
    """
    First, mine rules from KB and compute their confidence
    Next, use FactPredictor to predict facts
    Then, evaluate your approach
    """

    kb = KnowledgeBase(kb_file)
    print("Rules mined !")
    
    rules = load_rules(mined_rules_file)

    model = FactPredictor(rules)
    model.predict(kb)
    print("Facts predicted !")

    with open(predicted_facts_file, 'w', encoding='utf-8') as res:
        for key, value in model.predicted.items():
            for tup in value:
                res.write(tup[0] + "\t" + key + "\t" + tup[1] + "\n")

run()
evaluate(kb_file, predicted_facts_file)
