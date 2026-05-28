from flask import Flask, render_template, request, jsonify
from transformers import AutoModelForImageClassification
from PIL import Image
from torchvision import transforms
import torch
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MODEL_NAME = "NonoBru/fruit-classifier-1.0"

# Load model
model = AutoModelForImageClassification.from_pretrained(MODEL_NAME)
model.eval()

# Manual preprocessing (same as your colab)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# Valid fruits and vegetables list
VALID_ITEMS = {
    'apple', 'apricot', 'avocado', 'banana', 'blackberry', 'blueberry',
    'cantaloupe', 'cherry', 'coconut', 'cranberry', 'date', 'dragon_fruit',
    'fig', 'grape', 'grapefruit', 'guava', 'honeydew', 'kiwi', 'mango',
    'nectarine', 'orange', 'papaya', 'passion_fruit', 'peach', 'pear',
    'pineapple', 'plum', 'pomegranate', 'raspberry', 'strawberry', 'watermelon',
    'asparagus', 'bell_pepper', 'broccoli', 'cabbage', 'carrot', 'cauliflower',
    'celery', 'corn', 'cucumber', 'eggplant', 'leek', 'lettuce', 'pea',
    'potato', 'radish', 'spinach', 'sweet_potato', 'tomato', 'zucchini'
}

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files["image"]
        filename = file.filename
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)

        image = Image.open(path).convert("RGB")
        input_tensor = transform(image).unsqueeze(0)

        with torch.no_grad():
            outputs = model(input_tensor)

        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        top_prob, top_idx = torch.max(probs, dim=-1)

        labels = model.config.id2label
        prediction = labels[top_idx.item()]
        confidence = float(top_prob.item() * 100)

        # Check if confidence is below 10%
        if confidence < 10:
            return jsonify({
                "success": False,
                "is_valid": False,
                "low_confidence": True,
                "message": "Low confidence - Not a fruit/vegetable or unclear image",
                "prediction": prediction,
                "confidence": round(confidence, 2),
                "image_path": f"/uploads/{filename}"
            })

        # Check if prediction is in our valid fruits/vegetables list
        prediction_normalized = prediction.lower().replace(' ', '_')
        
        if prediction_normalized not in VALID_ITEMS:
            return jsonify({
                "success": False,
                "is_valid": False,
                "low_confidence": False,
                "message": "Not a fruit or vegetable",
                "prediction": prediction,
                "confidence": round(confidence, 2),
                "image_path": f"/uploads/{filename}"
            })

        return jsonify({
            "success": True,
            "is_valid": True,
            "prediction": prediction,
            "confidence": round(confidence, 2),
            "image_path": f"/uploads/{filename}"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/get_details/<item_name>")
def get_details(item_name):
    import sqlite3
    try:
        # Connect to database
        conn = sqlite3.connect('fruits_vegetables.db')
        cursor = conn.cursor()
        
        # Normalize the item name
        item_key = item_name.lower().replace(' ', '_')
        
        # Query database
        cursor.execute('''
        SELECT name, emoji, category, description, nutrition, uses, facts
        FROM items
        WHERE name_key = ?
        ''', (item_key,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            data = {
                "name": result[0],
                "emoji": result[1],
                "category": result[2],
                "description": result[3],
                "nutrition": result[4],
                "uses": result[5],
                "facts": result[6]
            }
            return jsonify({
                "success": True,
                "data": data
            })
        else:
            return jsonify({
                "success": False,
                "message": "Item not found in database"
            })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == "__main__":
    app.run(debug=True)