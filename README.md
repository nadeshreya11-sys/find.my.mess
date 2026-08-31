# FindMyMess 🍱
> **"Find Your Mess. Find Your Meal."**

FindMyMess is a complete, beginner-friendly full-stack web application designed for students and young professionals to search, filter, and review local mess and food services in their area. This project is structured specifically to help second-year computer science students understand web development fundamentals, database relationships, user authentication, and role-based permissions using Python, Flask, and Tailwind CSS.

---

## 🚀 Features

### 👥 User Roles & Permissions
1. **Student / Regular User:** Can register, search messes, apply budget and rating filters, view weekly menus, view contact numbers, read other reviews, and write/edit/delete their own reviews.
2. **Mess Owner:** Can register, access an owner dashboard, add their mess listing (with image upload, weekly menus, price, contact, etc.), edit/delete their own messes, and view reviews. New messes start in a **Pending** status.
3. **Main Admin:** Can access a system dashboard showing statistics, activate/deactivate user accounts, moderate reviews (delete inappropriate ones), approve/reject pending mess requests, and delete messes.

---

## 🛠️ Technologies Used
- **Backend:** Python, Flask, Flask-SQLAlchemy (ORM), Flask-Login (session-based authentication), Flask-WTF (forms & CSRF security), Werkzeug (password hashing)
- **Frontend:** HTML5, Jinja2 Templates, Tailwind CSS (loaded via CDN - no NPM/Node setup required), Vanilla JavaScript (minimal)
- **Database:** SQLite (file-based database, perfect for local running)

---

## 📁 Project Structure
Here is an overview of the project structure and what each file does:
```text
findmesses/
│
├── app.py                      # Main entry point (initializes app, database, login manager, routes)
├── config.py                   # Configuration settings (database path, keys, upload paths)
├── models.py                   # SQLAlchemy database models (User, Mess, Review)
├── forms.py                    # Flask-WTF Forms with validators (Login, Register, Mess, Review)
├── decorators.py               # Custom role decorators (@admin_required, @owner_required)
├── seed.py                     # Initial seed database script (creates admin, owners, messes, reviews)
├── requirements.txt            # Python dependencies (Flask, SQLAlchemy, WTForms, etc.)
├── README.md                   # Setup and execution instructions (this file)
│
├── static/
│   ├── images/
│   │   ├── logo.jpg            # Application logo image (uploaded by user)
│   │   └── hero.jpg            # Homepage hero banner image (uploaded by user)
│   └── uploads/                # Directory where uploaded mess images are stored
│
└── templates/                  # Jinja2 HTML Templates
    ├── base.html               # Shared layout (Tailwind, fonts, alerts/flash banners)
    ├── navbar.html             # Context-aware navigation bar
    ├── footer.html             # Footer with copyright and quick links
    ├── index.html              # Homepage (Hero search, featured messes)
    ├── messes.html             # Mess Listing page with search and filters
    ├── mess_detail.html        # Mess Detail page (reviews list, location, menu)
    ├── login.html              # Login form
    ├── register.html           # User & Owner registration form
    ├── edit_review.html        # Separate page to edit a submitted review
    │
    ├── errors/                 # HTTP Error Pages (Tailwind styled)
    │   ├── 403.html            # Access Denied / Forbidden
    │   ├── 404.html            # Page Not Found
    │   └── 500.html            # Server Error
    │
    ├── user/                   # User dashboard & profile
    │   ├── dashboard.html      # Reviews management table
    │   └── profile.html        # Edit profile details
    │
    ├── owner/                  # Owner dashboard & mess management
    │   ├── dashboard.html      # Owner stats and listings list
    │   ├── add_mess.html       # Add mess form (multipart/form-data upload)
    │   ├── edit_mess.html      # Edit mess details and swap images
    │   └── messes.html         # List view of owned messes
    │
    └── admin/                  # Admin dashboard & controls
        ├── dashboard.html      # Stats dashboard and quick approvals
        ├── users.html          # Panel to toggle user active status
        ├── messes.html         # Approve, reject, edit, or delete messes
        └── reviews.html        # Moderate (delete) any reviews
```

---

## 💻 Installation & Local Setup (Windows)

Follow these simple steps on your Windows machine to run the project locally. 

### 1. Clone or Open the Project
Ensure you are inside the directory containing the project:
```powershell
# Open terminal (PowerShell or CMD) and navigate to project folder:
cd c:\Users\nades\OneDrive\Desktop\findmesses
```

### 2. Create a Virtual Environment
A virtual environment keeps the project dependencies isolated from other Python packages on your computer.
```powershell
python -m venv venv
```

### 3. Activate the Virtual Environment
Activate the environment so any packages installed go into this folder.
* **In PowerShell:**
  ```powershell
  venv\Scripts\Activate.ps1
  ```
* **In Command Prompt (CMD):**
  ```cmd
  venv\Scripts\activate.bat
  ```

### 4. Install Dependencies
Install all required libraries using pip:
```powershell
pip install -r requirements.txt
```

### 5. Initialize & Seed the Database
Run the seed script to create all database tables and load sample users, messes, and reviews.
```powershell
python seed.py
```
*Note: This will output details confirming the creation of the administrator, owners, student users, and reviews.*

### 6. Run the Application
Start the local development server:
```powershell
python app.py
```
You should see:
```text
FindMyMess Application Started Successfully!
Database tables validated.
* Running on http://127.0.0.1:5000
```
Open your browser and navigate to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**.

---

## 🔑 Sample Login Credentials (Seeded Accounts)

You can log in with any of these pre-configured accounts to test role-based access:

| Role | Email Address | Password | Name / Purpose |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@findmymess.com` | `adminpassword` | Main Admin (Approve messes, deactivate users) |
| **Mess Owner** | `owner1@findmymess.com` | `ownerpassword` | Ramesh Sharma (Owns Balaji Mess, Annpurna Tiffin, Punjabi Zaika) |
| **Mess Owner** | `owner2@findmymess.com` | `ownerpassword` | Priya Patel (Owns Priya's Homely Non-Veg, South Indian Food Corner) |
| **Student User** | `student1@findmymess.com` | `studentpassword` | Amit Kumar (Regular user, writes reviews) |
| **Student User** | `student2@findmymess.com` | `studentpassword` | Sneha Rao (Regular user, writes reviews) |

---

## 🔒 Security & Role-Based Access Control (How it works)

### 1. Password Hashing
We never store plain text passwords in the database. When users register or when the database is seeded, we use the `werkzeug.security` helper method `generate_password_hash()`. When a user attempts to log in, `check_password_hash()` compares the hash securely.

### 2. Session Management
Flask-Login is used to manage sessions. Authenticated users are cached via cookie-based sessions, and `current_user` can be accessed in Python and Jinja2 templates.

### 3. Role Checking Decorators
We write custom decorators in `decorators.py` to intercept unauthorized access.
- `@admin_required`: Checks if the logged-in user has `role == 'admin'`. If not, redirects to their corresponding dashboard with a warning flash message.
- `@owner_required`: Checks if the logged-in user has `role == 'owner'`.
- `@login_required` (built into Flask-Login): Restricts access to authenticated sessions.

### 4. Ownership Verification
In controller routes (e.g., editing a mess, deleting a review), the code explicitly checks that the `current_user.id` matches the record's `owner_id` or `user_id`. This prevents malicious users from typing a custom URL parameter to edit or delete someone else's listing.
```python
if mess.owner_id != current_user.id:
    flash('Access Denied. You cannot modify messes owned by other providers.', 'danger')
    return redirect(url_for('owner_dashboard'))
```

---

## 💡 How to Add More Admin Accounts
If you want to manually create an admin account, you can use the Flask Shell or modify `seed.py` by setting `role="admin"`. 
Example in Python code:
```python
new_admin = User(name="Support Admin", email="support@findmymess.com", role="admin", is_active=True)
new_admin.set_password("your-strong-password")
db.session.add(new_admin)
db.session.commit()
```
