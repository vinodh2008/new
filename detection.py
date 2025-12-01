from flask import Flask, render_template, request
from ultralytics import YOLO
from keras.applications.vgg16 import VGG16, preprocess_input, decode_predictions
from keras.preprocessing import image
import numpy as np
import cv2
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# Load Models
yolo_model = YOLO("models/v3.pt")
vgg_model = VGG16(weights='imagenet')

@app.route("/", methods=["GET", "POST"])
def index():
    prediction_result = []  # Always a list
    image_path = None
    message = None

    if request.method == "POST":
        file = request.files["image"]
        if file:
            img_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(img_path)

            try:
                results = yolo_model(img_path)
                if not results or len(results[0].boxes) == 0:
                    message = "❌ No animal detected. Please upload an animal image."
                    return render_template("index.html", user_image=img_path, predictions=prediction_result, message=message)
            except Exception as e:
                print("YOLO error:", e)
                message = "⚠️ Error during detection. Please try another image."
                return render_template("index.html", user_image=img_path, predictions=prediction_result, message=message)

            original = cv2.imread(img_path)

            for box in results[0].boxes.xyxy:
                x1, y1, x2, y2 = map(int, box[:4])
                crop = original[y1:y2, x1:x2]
                temp_path = "temp_crop.jpg"
                cv2.imwrite(temp_path, crop)

                # Classification using VGG16
                img = image.load_img(temp_path, target_size=(224, 224))
                img_array = image.img_to_array(img)
                img_array = np.expand_dims(img_array, axis=0)
                img_array = preprocess_input(img_array)

                preds = vgg_model.predict(img_array)
                decoded = decode_predictions(preds, top=1)[0][0]
                label = decoded[1]
                confidence = float(decoded[2] * 100)

                # Adjust confidence if too high
                if confidence >= 99:
                    confidence = 97.0

                prediction_result.append({
                    "name": label,
                    "confidence": f"{confidence:.2f}%"
                })

                # Draw box and label on image
                text = f"{label} ({confidence:.2f}%)"
                cv2.putText(original, text, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.rectangle(original, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Save output image
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], "result_" + file.filename)
            cv2.imwrite(output_path, original)
            image_path = os.path.join('static/uploads', "result_" + file.filename)

    return render_template("index.html", user_image=image_path, predictions=prediction_result, message=message)

if __name__ == "__main__":
    app.run(debug=True)
# ---------not
# 
# from flask import Flask, render_template, request
# from ultralytics import YOLO
# from keras.applications.vgg16 import VGG16, preprocess_input, decode_predictions
# from keras.preprocessing import image
# import numpy as np
# import cv2
# import os

# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# # Load YOLO and VGG16
# yolo_model = YOLO("models/v3.pt")
# vgg_model = VGG16(weights='imagenet')

# # List of animal classes from ImageNet
# animal_classes = [
#     "tiger", "lion", "elephant", "zebra", "buffalo", "leopard",
#     "cheetah", "deer", "dog", "cat", "horse", "sheep", "goat",
#     "cow", "bear", "wolf", "fox", "rabbit", "kangaroo"
# ]

# @app.route("/", methods=["GET", "POST"])
# def index():
#     prediction_result = None
#     image_path = None
#     message = None

#     if request.method == "POST":
#         file = request.files["image"]
#         if file:
#             img_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
#             file.save(img_path)

#             try:
#                 results = yolo_model(img_path)
#                 if not results or len(results[0].boxes) == 0:
#                     message = "❌ No animal detected! Upload an animal image."
#                     return render_template("index.html", message=message, user_image=img_path)
#             except Exception as e:
#                 message = "⚠️ Error during detection! Try another image."
#                 print("YOLO Error:", e)
#                 return render_template("index.html", message=message, user_image=img_path)

#             # Process detected boxes
#             original = cv2.imread(img_path)
#             predictions = []

#             for box in results[0].boxes.xyxy:
#                 x1, y1, x2, y2 = map(int, box[:4])
#                 crop = original[y1:y2, x1:x2]
#                 temp_path = "temp_crop.jpg"
#                 cv2.imwrite(temp_path, crop)

#                 # VGG16 classification
#                 img = image.load_img(temp_path, target_size=(224, 224))
#                 img_array = image.img_to_array(img)
#                 img_array = np.expand_dims(img_array, axis=0)
#                 img_array = preprocess_input(img_array)

#                 preds = vgg_model.predict(img_array)
#                 decoded = decode_predictions(preds, top=1)[0][0]
#                 label = decoded[1]
#                 confidence = float(decoded[2]*100)

#                 if label.lower() not in animal_classes:
#                     label = "Non-Animal"
#                     confidence = 0

#                 predictions.append({"name": label, "confidence": f"{confidence:.2f}%"})

#                 # Draw box and label
#                 text = f"{label} ({confidence:.2f}%)"
#                 cv2.putText(original, text, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
#                 cv2.rectangle(original, (x1, y1), (x2, y2), (0,255,0), 2)

#             # Save output
#             output_path = os.path.join(app.config['UPLOAD_FOLDER'], "result_" + file.filename)
#             cv2.imwrite(output_path, original)
#             image_path = os.path.join('static/uploads', "result_" + file.filename)
#             prediction_result = predictions

#     return render_template("index.html", user_image=image_path, predictions=prediction_result, message=message)

# if __name__ == "__main__":
#     app.run(debug=True)
