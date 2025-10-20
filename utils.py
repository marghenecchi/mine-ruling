from itertools import product

def load_rules(rules_file):
    """
    Load rules from file.

    """
    rules = []
    with open(rules_file, 'r', encoding='utf-8') as f_in:
        for rule in f_in:
            new_rule = Rule()
            body, head = rule.strip().split("=>")
            body_atoms = body.split("&&")
            # body
            for atom in body_atoms:
                relation, variables = atom.split("(")
                subj, obj = variables.replace(')', '').split(",")
                new_atom = Atom(rel=relation.strip(), subject=subj.strip(), obj=obj.strip())
                new_rule.body.append(new_atom)
            # head
            relation, variables = head.split("(")
            subj, obj = variables.replace(')', '').split(",")
            head_atom = Atom(rel=relation.strip(), subject=subj.strip(), obj=obj.strip())
            new_rule.head = head_atom
            rules.append(new_rule)

    return rules


def evaluate(goldstandard_file, student_file):
    true_pos = 0
    false_pos = 0
    false_neg = 0
    goldstandard = dict()
    student = dict()
    with open(goldstandard_file, 'r', encoding="utf-8") as f:
        for line in f:
            temp = line.split("\t")
            if len(temp) != 3:
                print("The line:", line, "has an incorrect number of tabs")
            else:
                if temp[1].strip() in goldstandard:
                    goldstandard[temp[1].strip()].add((temp[0].strip(), temp[2].strip()))
                else:
                    goldstandard[temp[1].strip()] = set()
                    goldstandard[temp[1].strip()].add((temp[0].strip(), temp[2].strip()))

    with open(student_file, 'r', encoding="utf-8") as f:
        for line in f:
            temp = line.split("\t")
            if len(temp) != 3:
                print("The line:", line, "has an incorrect number of tabs")
            else:
                if temp[1].strip() in student:
                    student[temp[1].strip()].add((temp[0].strip(), temp[2].strip()))
                else:
                    student[temp[1].strip()] = set()
                    student[temp[1].strip()].add((temp[0].strip(), temp[2].strip()))

    for key, value in student.items():
        if key in goldstandard:
            for tup in value:
                if tup in goldstandard[key]:
                    true_pos += 1
                else:
                    false_pos += 1

    for key, value in goldstandard.items():
        if key not in student:
            for tup in value:
                false_neg += 1
        else:
            for tup in value:
                if tup not in student[key]:
                    false_neg += 1

    if true_pos + false_pos != 0:
        precision = float(true_pos) / (true_pos + false_pos)
    else:
        precision = 0.0

    if true_pos + false_neg != 0:
        recall = float(true_pos) / (true_pos + false_neg)
    else:
        recall = 0.0

    beta = 1.0

    if precision + recall != 0.0:
        f1 = (1 + beta * beta) * precision * recall / (beta * beta * precision + recall)
    else:
        f1 = 0.0

    beta = 2.0

    if precision + recall != 0.0:
        f2 = (1 + beta * beta) * precision * recall / (beta * beta * precision + recall)
    else:
        f2 = 0.0

    beta = 0.5

    if precision + recall != 0.0:
        f05 = (1 + beta * beta) * precision * recall / (beta * beta * precision + recall)
    else:
        f05 = 0.0

    print("Precision:", precision*100)
    print("Recall:", recall*100)
    print("F1:", f1*100)
    print("F0.5:", f05*100)
    print("F2:", f2*100)

class Atom:
    """
    Logical atom of the following form relation(subject, obj)

    """
    def __init__(self, rel=None, subject=None, obj=None):
        self.relation = rel
        self.subject = subject
        self.obj = obj

    def to_string(self):
        """
        Convert Atom object to string for printing.
        Output format: relation(x, y)
        :return: String - Atom to print
        """
        return self.relation + "(" + self.subject + ", " + self.obj + ")"

    def holds(self, kb, binding=None):
        """
        :param binding: Mapping from abstract variable to entities in KB. If it is not provided, it is assumed that the
        self.subject and self.obj contain the constants.
        :param kb: Knowledge base
        :return: Boolean - True if Atom holds in Kb. Atom holds in Kb if it appears in Kb.
        """
        if binding is None:
            binding = dict()
        binding.setdefault(self.subject, self.subject)
        binding.setdefault(self.obj, self.obj)
        if binding[self.subject] in kb.facts:
            if self.relation in kb.facts[binding[self.subject]]:
                return binding[self.obj] in kb.facts[binding[self.subject]][self.relation]
        return False

    def is_equal(self, atom):
        """
        Returns True if two atoms are completely the same (same subject, relation and object)
        """
        return self.relation == atom.relation and self.subject == atom.subject and self.obj == atom.obj


class Rule:
    """
    Logical rule in form  body => head.
    Body consists of list of Atoms, head is a single Atom.
    """
    def __init__(self, head_atom=None, body=None):
        if body is None:
            body = []
        self.head = head_atom
        self.body = body

    def holds(self, kb, binding=None):
        """
        :param binding: Mapping from abstract variable to entities in KB. Instantiation of a rule.
        :param kb: Knowledge Base
        :return: Boolean - True if rule holds. Rule holds if head hodls or any of the atoms in the body doesn't hold.

        """
        return self.head.holds(kb, binding) or not any(atom.holds(kb, binding) for atom in self.body)

    def holds_body(self, kb, binding=None):
        """
        Check if the body of the rule holds in order to predict new fact.

        :param binding: Mapping from abstract variable to entities in KB. Instantiation of a rule body.
        :param kb: Knowledge Base
        :return: Boolean - True if rule holds. Rule holds if head holds or any of the atoms in the body doesn't hold.
        """

        return all([atom.holds(kb, binding) for atom in self.body])

    @property
    def to_string(self):
        """
        Convert Rule object to string for printing.
        Output format: a && b => c(ska)

        :return: String - Rule to print
        """
        str_rule = ''
        for b in self.body:
            if str_rule != '':
                str_rule += " && "
            str_rule += b.to_string()
        str_rule += " => "
        str_rule += self.head.to_string()

        return str_rule


class KnowledgeBase:
    """
    A simple knowledge base. Don't modify this code.

    Load the knowledge base:
        kb = KnowledgeBase("facts.tsv")

    The facts are stored in a dictionary kb.facts:
        - For each entity and a relation you can retrieve the set of objects.

    """
    __author__ = "Fabian Suchanek"

    def __init__(self, kbFile):
        self.facts = {}
        self.relations_subj = {}
        self.relations_obj = {}
        self.entities = set()
        with open(kbFile, encoding="utf-8") as file:
            print("Loading", kbFile, end="...", flush=True)
            for line in file:
                split_line = line.split('\t')
                if len(split_line) < 3:
                    raise RuntimeError("The file is not a valid KB file")
                subject = split_line[0]
                relation = split_line[1]
                obj = split_line[2].strip("\n")
                self.facts.setdefault(subject, {})
                self.facts[subject].setdefault(relation, set())
                self.facts[subject][relation].add(obj)
                
                self.relations_subj.setdefault(relation, set())
                self.relations_subj[relation].add(subject)
                
                self.relations_obj.setdefault(relation, set())
                self.relations_obj[relation].add(obj)
                
                self.entities.add(subject)
                self.entities.add(obj)
        print("done", flush=True)


class FactPredictor:
    """
    Model for prediction of new facts.
    model = FactPredictor(list_of_rules)
    Model then makes predictions using the rules provided.
    """

    def __init__(self, rule_list):
        self.rules = rule_list
        self.predicted = {}
        
    def predict(self, kb):
        """
        Takes the list of rules.
        Applies rule, one by one and when rule holds it predicts a new fact.
        Each fact, true or false is predicted only once.
        """
        self.predicted = {}
        for rule in self.rules:
            stop = False
            for atom in rule.body:
                if atom.is_equal(rule.head):
                    print(rule.to_string + " is not valid rule. The head atom appears in the body. Predictions from this rule will not be taken into account.")
                    stop = True
                    break
            if stop:
                continue
            
            bindings = get_possible_bindings(rule, kb) #build all possible bindings for these abstract variables
            
            for binding in bindings:
                if rule.holds_body(kb, binding):
                    self.predicted.setdefault(rule.head.relation, set())
                    self.predicted[rule.head.relation].add(
                        (binding[rule.head.subject], binding[rule.head.obj]))
                            

def get_possible_bindings(rule, kb):
    possible_values = {}
    
    #Check validity of the rule: no dangling variable is allowed in the rule head
    var = set()
    for atom in rule.body:
        var.add(atom.subject)
        var.add(atom.obj)
    if rule.head.subject not in var or rule.head.obj not in var:
        raise Exception("Invalid Rule ({0}): dangling variable in rule head".format(rule.to_string))
        
    
    for atom in rule.body:
        subj = atom.subject
        obj = atom.obj
        rel = atom.relation

        if subj in possible_values:
            possible_values[subj] = set.intersection(possible_values[subj], kb.relations_subj[rel])
        else:
            possible_values[subj] = kb.relations_subj[rel]
        
        if obj in possible_values:
            possible_values[obj] = set.intersection(possible_values[obj], kb.relations_obj[rel])
        else:
            possible_values[obj] = kb.relations_obj[rel]
    keys = {i: k for (i,k) in enumerate(possible_values.keys())}
    binding_tuples = list(product(*possible_values.values()))

    bindings = [{keys[i]: binding_entity for (i, binding_entity) in enumerate(binding_tuple)} for binding_tuple in binding_tuples]
    
    return bindings