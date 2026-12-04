from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, NameObject, TextStringObject
original = r"C:\Users\kousa\Downloads\CERT-1085.pdf"
output = r"C:\Users\kousa\Downloads\CERT-1085-Modified.pdf"

reader = PdfReader(original)
page = reader.pages[0]

content = ContentStream(page.get_contents(), reader)

replaced = False

for operands, operator in content.operations:
    if operator == b"Tj":
        if operands and str(operands[0]) == "Arpitha":
            operands[0] = TextStringObject("YAMI")
            replaced = True

if not replaced:
    raise ValueError("Student name was not found.")

writer = PdfWriter()
page[NameObject("/Contents")] = writer._add_object(content)
writer.add_page(page)

with open(output, "wb") as file:
    if reader.metadata:
        writer.add_metadata({
        k: str(v)
        for k, v in reader.metadata.items()
        if v is not None
    })
    writer.write(file)

print("Modified test PDF created:", output)