from flask import Flask, render_template, request
import spacy

app = Flask(__name__)
nlp = spacy.load("en_core_web_sm")

def generate_uml(text):
    doc = nlp(text)

    classes = set()
    relationships = []

    for sent in doc.sents:
        sentence_text = sent.text.lower()

        # Inheritance
        if " is a " in sentence_text:
            parts = sentence_text.split(" is a ")
            
            child = parts[0].strip().replace(".", "").capitalize()
            parent = parts[1].strip().replace(".", "").capitalize()

            classes.add(child)
            classes.add(parent)
            relationships.append((child, parent, "inheritance"))
            continue

        # Aggregation
        if " has a " in sentence_text:
            parts = sentence_text.split(" has a ")
            whole = parts[0].strip().replace(".", "").capitalize()
            part = parts[1].strip().replace(".", "").capitalize()

            classes.add(whole)
            classes.add(part)
            relationships.append((whole, part, "aggregation"))
            continue

        # Association
        for token in sent:
            if token.pos_ == "NOUN":
                classes.add(token.text.capitalize())

        for token in sent:
            if token.pos_ == "VERB":
                subject = None
                obj = None

                for child in token.children:
                    if child.dep_ == "nsubj":
                        subject = child.text.capitalize()
                    if child.dep_ == "dobj":
                        obj = child.text.capitalize()

                if subject and obj:
                    relationships.append((subject, obj, token.text))

    uml_code = "@startuml\n"

    for cls in classes:
        uml_code += f"class {cls}\n"

    for rel in relationships:
        if rel[2] == "inheritance":
            uml_code += f"{rel[0]} --|> {rel[1]}\n"
        elif rel[2] == "aggregation":
            uml_code += f"{rel[0]} o-- {rel[1]}\n"
        else:
            uml_code += f"{rel[0]} --> {rel[1]} : {rel[2]}\n"

    uml_code += "@enduml"

    return uml_code


@app.route("/", methods=["GET", "POST"])
def index():
    uml_code = ""
    if request.method == "POST":
        text = request.form["srs_text"]
        uml_code = generate_uml(text)

    return render_template("index.html", uml_code=uml_code)


if __name__ == "__main__":
    app.run(debug=True)