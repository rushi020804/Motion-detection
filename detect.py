import cv2
import smtplib
import time
import os
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart


SENDER_EMAIL = '04fingerprints@gmail.com'
RECEIVER_EMAIL = 'goat020804@gmail.com'
PASSWORD = 'ahxb yqvk ciey wpcx'
COOLDOWN_SECONDS = 60  
IMAGE_PATH = 'intruder.jpg'

last_email_time = 0

def send_email(image_path):
    try:
        msg = MIMEMultipart()
        msg['Subject'] = 'Motion Detected!'
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL

        with open(image_path, 'rb') as f:
            img = MIMEImage(f.read())
            msg.attach(img)

        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())

        print("[INFO] Email sent successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")

def motion_detected(frame):
    timestamp = int(time.time())
    filename = f"intruder_{timestamp}.jpg"
    cv2.imwrite(filename, frame)
    return filename


cap = cv2.VideoCapture(0)
ret, frame1 = cap.read()

if not ret:
    print("[ERROR] Could not read from camera.")
    cap.release()
    exit()

gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)

try:
    while True:
        ret, frame2 = cap.read()
        if not ret:
            break

        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(gray1, gray2)
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion = False
        for contour in contours:
            if cv2.contourArea(contour) > 1000:
                motion = True
                break

        if motion and (time.time() - last_email_time > COOLDOWN_SECONDS):
            print("[INFO] Motion detected!")
            image_file = motion_detected(frame2)
            send_email(image_file)
            last_email_time = time.time()
            os.remove(image_file)  # Delete the image after sending

        cv2.imshow("Surveillance", frame2)
        gray1 = gray2

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("[INFO] Interrupted by user.")

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Resources released. Exiting.")
