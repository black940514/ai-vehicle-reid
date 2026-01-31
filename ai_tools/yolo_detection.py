#!/usr/bin/env python3
"""
YOLO-based vehicle detection and license plate detection
Uses YOLOv8 for vehicle detection and object recognition
"""

import os

import cv2
from ultralytics import YOLO


def detect_vehicles_yolo(image_path, model_path="yolov8n.pt"):
    """
    Detect vehicles in image using YOLO
    """
    # Load YOLO model
    model = YOLO(model_path)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")

    # Run inference
    results = model(image)

    # Extract vehicle detections (cars, trucks, buses, motorcycles)
    vehicle_classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck in COCO dataset
    vehicles = []

    for result in results:
        boxes = result.boxes
        if boxes is not None:
            for box in boxes:
                class_id = int(box.cls[0])
                if class_id in vehicle_classes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    class_name = model.names[class_id]
                    vehicles.append({
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': confidence,
                        'class': class_name
                    })

    return image, vehicles


def detect_objects_yolo(image_path, model_path="yolov8n.pt", confidence_threshold=0.25):
    """
    Detect all objects in image using YOLO
    """
    # Load YOLO model
    model = YOLO(model_path)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")

    # Run inference
    results = model(image)

    # Extract all detections
    detections = []

    for result in results:
        boxes = result.boxes
        if boxes is not None:
            for box in boxes:
                confidence = float(box.conf[0])
                if confidence >= confidence_threshold:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    class_id = int(box.cls[0])
                    class_name = model.names[class_id]
                    detections.append({
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': confidence,
                        'class': class_name,
                        'class_id': class_id
                    })

    return image, detections


def crop_detection(image, bbox):
    """
    Crop detected object from image using bounding box
    """
    x1, y1, x2, y2 = bbox
    cropped = image[y1:y2, x1:x2]
    return cropped


def analyze_detection(detection):
    """
    Analyze detection results
    """
    bbox = detection['bbox']
    confidence = detection['confidence']
    class_name = detection['class']

    x1, y1, x2, y2 = bbox
    width = x2 - x1
    height = y2 - y1
    area = width * height
    aspect_ratio = width / height if height > 0 else 0

    return {
        'class': class_name,
        'confidence': confidence,
        'bbox': bbox,
        'width': width,
        'height': height,
        'area': area,
        'aspect_ratio': aspect_ratio
    }


def main():
    """
    Main function to detect objects using YOLO
    """
    image_path = "../webadmin/images/0001.jpg"
    model_path = "yolov8n.pt"

    # Check if image exists
    if not os.path.exists(image_path):
        print(f"Error: Image file {image_path} not found")
        print("Available files:")
        if os.path.exists("images"):
            for file in os.listdir("images"):
                print(f"  - images/{file}")
        return

    try:
        print(f"Processing image: {image_path}")
        print(f"Using YOLO model: {model_path}")

        # Detect vehicles specifically
        print("\n=== Vehicle Detection ===")
        image, vehicles = detect_vehicles_yolo(image_path, model_path)

        if vehicles:
            print(f"Found {len(vehicles)} vehicle(s)")
            for i, vehicle in enumerate(vehicles):
                analysis = analyze_detection(vehicle)
                print(f"\nVehicle {i + 1}:")
                print(f"  Class: {analysis['class']}")
                print(f"  Confidence: {analysis['confidence']:.3f}")
                print(f"  Bounding box: {analysis['bbox']}")
                print(f"  Size: {analysis['width']}x{analysis['height']} (area: {analysis['area']})")
                print(f"  Aspect ratio: {analysis['aspect_ratio']:.2f}")
        else:
            print("No vehicles detected")

        # Detect all objects
        print("\n=== All Object Detection ===")
        image, detections = detect_objects_yolo(image_path, model_path, confidence_threshold=0.25)

        if detections:
            print(f"Found {len(detections)} object(s)")
            class_counts = {}
            for detection in detections:
                class_name = detection['class']
                class_counts[class_name] = class_counts.get(class_name, 0) + 1

            print("\nObject classes found:")
            for class_name, count in sorted(class_counts.items()):
                print(f"  {class_name}: {count}")

            # Show top 10 detections by confidence
            print("\nTop detections by confidence:")
            sorted_detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
            for i, detection in enumerate(sorted_detections[:10]):
                analysis = analyze_detection(detection)
                print(f"  {i + 1}. {analysis['class']} (conf: {analysis['confidence']:.3f})")
        else:
            print("No objects detected")

        # Draw all detections on image
        display_image = image.copy()

        # Draw vehicles in green
        for i, vehicle in enumerate(vehicles):
            x1, y1, x2, y2 = vehicle['bbox']
            cv2.rectangle(display_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"{vehicle['class']} {vehicle['confidence']:.2f}"
            cv2.putText(display_image, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Draw other objects in blue
        for detection in detections:
            if detection['class'] not in ['car', 'motorcycle', 'bus', 'truck']:
                x1, y1, x2, y2 = detection['bbox']
                cv2.rectangle(display_image, (x1, y1), (x2, y2), (255, 0, 0), 1)
                label = f"{detection['class']} {detection['confidence']:.2f}"
                cv2.putText(display_image, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)

        # Save result image
        result_filename = "yolo_detection_result.jpg"
        cv2.imwrite(result_filename, display_image)
        print(f"\nDetection result saved as: {result_filename}")

    except Exception as e:
        print(f"Error processing image: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
