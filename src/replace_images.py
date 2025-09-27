import os
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.parts.image import ImagePart


def replace_selected_images(docx_path, new_images_map, output_path):
    doc = Document(docx_path)
    rels = doc.part._rels

    # image rels sorted by rId
    image_rels = [rel for rel in rels.values() if "image" in rel.target_ref]
    image_rels_sorted = sorted(image_rels, key=lambda r: r.rId)

    # image names must match this order (5th to 11th image)
    replacement_keys = ["pci", "rsrp", "rsrq", "sinr", "throughput", "earfcn", "google_earth"]

    for i, rel in enumerate(image_rels_sorted):
        if 4 <= i <= 10:  # 5th to 11th
            new_key = replacement_keys[i - 4]
            new_image_path = new_images_map.get(new_key)
            if new_image_path and os.path.exists(new_image_path):
                with open(new_image_path, 'rb') as f:
                    rel._target._blob = f.read()
                # print(f"✅ Replaced image {i+1} with '{new_key}'")
            else:
                print(f"❌ Missing image for '{new_key}'")
        # else:
        #     print(f"⏩ Skipping image {i+1} (not in replacement range)")

    doc.save(output_path)
