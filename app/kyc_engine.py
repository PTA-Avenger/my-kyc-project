import cv2
import numpy as np
import easyocr
import re

# Initialize Reader once (Global variable) to save memory
reader = easyocr.Reader(['en'], gpu=False)

class KYCPipeline:
    @staticmethod
    def luhn_checksum(id_number):
        try:
            digits = [int(d) for d in str(id_number)]
            checksum = 0
            double = False
            for digit in reversed(digits):
                if double:
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                checksum += digit
                double = not double
            return (checksum % 10) == 0
        except ValueError:
            return False

    @staticmethod
    def order_points(pts):
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]
        return rect

    @staticmethod
    def four_point_transform(image, pts):
        rect = KYCPipeline.order_points(pts)
        (tl, tr, br, bl) = rect
        widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
        widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
        maxWidth = max(int(widthA), int(widthB))
        heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
        heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
        maxHeight = max(int(heightA), int(heightB))
        dst = np.array([
            [0, 0], [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1], [0, maxHeight - 1]], dtype="float32")
        M = cv2.getPerspectiveTransform(rect, dst)
        return cv2.warpPerspective(image, M, (maxWidth, maxHeight))

    @staticmethod
    def process_image(image_bytes):
        # 1. Convert bytes to OpenCV Image
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        orig = image.copy()

        # 2. Segmentation (Find Card)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edged = cv2.Canny(blur, 75, 200)
        contours, _ = cv2.findContours(edged.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]

        warped = image # Default to original if segmentation fails
        segmentation_success = False

        for c in contours:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                warped = KYCPipeline.four_point_transform(orig, approx.reshape(4, 2))
                segmentation_success = True
                break

        # 3. OCR on the (hopefully) cropped image
        results = reader.readtext(warped, detail=0)
        
        # 4. Extract Data
        data = {
            "id_number": None,
            "name_detected": False, # Placeholder logic
            "dob": None,
            "gender": None,
            "segmentation_success": segmentation_success
        }

        for line in results:
            clean_line = line.replace(" ", "")
            match = re.search(r'\d{13}', clean_line)
            if match:
                id_num = match.group()
                if KYCPipeline.luhn_checksum(id_num):
                    data["id_number"] = id_num
                    yymmdd = id_num[:6]
                    year = "19" + yymmdd[:2] if int(yymmdd[:2]) > 20 else "20" + yymmdd[:2]
                    data["dob"] = f"{year}-{yymmdd[2:4]}-{yymmdd[4:6]}"
                    data["gender"] = "Male" if int(id_num[6:10]) >= 5000 else "Female"
                    break
        
        return data