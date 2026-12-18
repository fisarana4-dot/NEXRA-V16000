import uuid
from catalog import add_product
from pdf_export import create_pdf
class NexraDigitalProductStudio:
    def __init__(self):
        self.name = "NEXRA Digital Product Studio"
    def create_product(self, title, category):
        product = {"id": "NEX-" + uuid.uuid4().hex[:8], "title": title, "category": category, "status": "draft"}
        add_product(product)
        return product
    def export_product(self, product, output_path):
        return {"product": product, "output": output_path, "status": "pending"}
    def list_formats(self):
        return ["PDF", "PNG", "JPG", "ZIP"]
    def quality_check(self, product):
        return {"checked": True, "status": "review_required"}
    def etsy_compliance(self, product):
        return {"policy_check": "pending", "human_approval": True}
    def save_product(self, product, path):
        import json
        with open(path, "w") as f:
            json.dump(product, f, indent=2)
        return path

    def generate_pdf(self, product, content):
        name = product["id"] + ".pdf"
        output = "exports/" + name
        create_pdf(product["title"], content, output)

        return output
