# WildLens - Animal Detection Project

A Flask web application for animal detection using YOLO and VGG16 models.

## Prerequisites

- Python 3.x
- Virtual environment (already set up in `venv/`)

## Installation & Setup

1. **Activate the virtual environment:**
   
   On Windows (PowerShell):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   
   On Windows (Command Prompt):
   ```cmd
   venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Project

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Run the Flask application:**
   ```bash
   python app.py
   ```

   Or alternatively:
   ```bash
   flask run
   ```

3. **Access the application:**
   - Open your web browser and go to: `http://127.0.0.1:5000` or `http://localhost:5000`

## Project Structure

- `frontend/app.py` - **Main Flask application** (authentication + detection functionality integrated)
- `frontend/templates/` - HTML templates for authentication (home, login, signup)
- `templates/index.html` - Detection page template (located in root templates/)
- `static/` - CSS, JavaScript, and uploaded images (located in root static/)
- `models/v3.pt` - YOLO model file for object detection
- `detection.py` - Original detection logic (now integrated into frontend/app.py)
- `requirements.txt` - Python dependencies

## How It Works

The application has been fully integrated:

1. **Authentication Flow**: 
   - Users start at the home page
   - Sign up for a new account or log in
   - After successful login, users are redirected to `/detect` (detection page)

2. **Detection Page**:
   - Protected route requiring login
   - Uses `templates/index.html` (from root templates/ folder)
   - Uses YOLO model for object detection
   - Uses VGG16 for animal classification
   - Displays results with bounding boxes and confidence scores

3. **File Structure**:
   - Flask app is in `frontend/app.py` but configured to use:
     - Root `templates/` folder for detection page (index.html)
     - Root `static/` folder for CSS, JS, and uploads
     - Frontend `templates/` folder for auth pages (home, login, signup)

## Usage

1. Start at the home page (`http://127.0.0.1:5000`)
2. Sign up for a new account or log in with existing credentials
3. After logging in, you'll be automatically redirected to the detection page (`/detect`)
4. Upload an image to detect animals
5. View the results with bounding boxes and confidence scores
6. Click "Logout" to return to the home page

## Notes

- The app uses SQLite database (`users.db`) for user management
- Model files should be in the `models/` directory
- Uploaded images are stored in `static/uploads/`

