import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tensorflow as tf
from streamlit_drawable_canvas import st_canvas
import sqlite3
import hashlib
from datetime import datetime
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Digital Signature Verification",
    page_icon="✍️",
    layout="wide"
)

# Database setup
def init_db():
    conn = sqlite3.connect('signatures.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  phone TEXT,
                  signature_image BLOB,
                  registration_date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS verifications
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  verification_date TEXT,
                  similarity_score REAL,
                  result TEXT,
                  FOREIGN KEY (user_id) REFERENCES users (id))''')
    conn.commit()
    conn.close()

# Load model
@st.cache_resource
def load_model():
    try:
        model = tf.keras.models.load_model('siamese_signature_model.h5')
        return model
    except:
        st.error("⚠️ Model file not found! Please ensure 'siamese_signature_model.h5' is in the same directory.")
        return None

# Image preprocessing
def preprocess_signature(image):
    """Preprocess signature image for model input"""
    if isinstance(image, Image.Image):
        img = np.array(image.convert('L'))
    else:
        img = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    img = cv2.resize(img, (128, 128))
    img = img / 255.0
    return img.reshape(1, 128, 128, 1)

# Database functions
def register_user(name, email, phone, signature_img):
    """Register a new user with their signature"""
    conn = sqlite3.connect('signatures.db')
    c = conn.cursor()
    
    # Convert image to bytes
    img_byte_arr = io.BytesIO()
    signature_img.save(img_byte_arr, format='PNG')
    img_bytes = img_byte_arr.getvalue()
    
    try:
        c.execute('''INSERT INTO users (name, email, phone, signature_image, registration_date)
                     VALUES (?, ?, ?, ?, ?)''',
                  (name, email, phone, img_bytes, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        return True, user_id
    except sqlite3.IntegrityError:
        conn.close()
        return False, None

def get_user_by_email(email):
    """Retrieve user information by email"""
    conn = sqlite3.connect('signatures.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = c.fetchone()
    conn.close()
    return user

def get_all_users():
    """Get all registered users"""
    conn = sqlite3.connect('signatures.db')
    c = conn.cursor()
    c.execute('SELECT id, name, email, phone, registration_date FROM users')
    users = c.fetchall()
    conn.close()
    return users

def save_verification_result(user_id, similarity_score, result):
    """Save verification attempt to database"""
    conn = sqlite3.connect('signatures.db')
    c = conn.cursor()
    c.execute('''INSERT INTO verifications (user_id, verification_date, similarity_score, result)
                 VALUES (?, ?, ?, ?)''',
              (user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), similarity_score, result))
    conn.commit()
    conn.close()

def bytes_to_image(img_bytes):
    """Convert bytes to PIL Image"""
    return Image.open(io.BytesIO(img_bytes))

# Initialize database
init_db()

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    </style>
""", unsafe_allow_html=True)

# Main app
st.markdown('<div class="main-header">✍️ Digital Signature Verification System</div>', unsafe_allow_html=True)

# Sidebar navigation
page = st.sidebar.selectbox("Navigation", ["🏠 Home", "📝 Register User", "✅ Verify Signature", "👥 View Users"])

model = load_model()

# HOME PAGE
if page == "🏠 Home":
    st.markdown("## Welcome to Digital Signature Verification System")
    st.markdown("""
    This system uses **Artificial Neural Networks (Siamese Network)** to verify digital signatures.
    
    ### Features:
    - 📝 **User Registration**: Register users with their signature samples
    - ✅ **Signature Verification**: Verify signatures using digital canvas
    - 🔐 **Secure Storage**: All signatures stored securely in database
    - 📊 **Verification History**: Track all verification attempts
    
    ### How to Use:
    1. **Register**: Go to 'Register User' and upload user details with signature
    2. **Verify**: Go to 'Verify Signature' and draw signature on canvas
    3. **View**: Check all registered users in 'View Users'
    
    ### Technology Stack:
    - **Deep Learning**: Siamese Neural Network
    - **Framework**: TensorFlow/Keras
    - **Frontend**: Streamlit
    - **Database**: SQLite
    """)
    
    if model is None:
        st.error("⚠️ Model not loaded. Please ensure the model file exists.")

# REGISTER USER PAGE
elif page == "📝 Register User":
    st.markdown("## Register New User")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### User Information")
        name = st.text_input("Full Name *", placeholder="Enter full name")
        email = st.text_input("Email Address *", placeholder="user@example.com")
        phone = st.text_input("Phone Number", placeholder="+91 XXXXXXXXXX")
        
    with col2:
        st.markdown("### Signature Upload")
        signature_file = st.file_uploader("Upload Signature Image *", type=['png', 'jpg', 'jpeg'])
        
        if signature_file:
            img = Image.open(signature_file)
            st.image(img, caption="Uploaded Signature", width=300)
    
    st.markdown("---")
    
    if st.button("🔒 Register User", type="primary"):
        if not name or not email or not signature_file:
            st.error("❌ Please fill all required fields (*)")
        else:
            img = Image.open(signature_file)
            success, user_id = register_user(name, email, phone, img)
            
            if success:
                st.success(f"✅ User registered successfully! User ID: {user_id}")
                st.balloons()
            else:
                st.error("❌ Email already exists! Please use a different email.")

# VERIFY SIGNATURE PAGE
elif page == "✅ Verify Signature":
    st.markdown("## Verify Signature")
    
    if model is None:
        st.error("⚠️ Cannot verify - Model not loaded!")
    else:
        # User selection
        users = get_all_users()
        if not users:
            st.warning("⚠️ No users registered yet. Please register a user first.")
        else:
            user_options = {f"{user[1]} ({user[2]})": user[0] for user in users}
            selected_user = st.selectbox("Select User to Verify", list(user_options.keys()))
            user_id = user_options[selected_user]
            
            # Get user's registered signature
            user = get_user_by_email(selected_user.split('(')[1].strip(')'))
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("### Registered Signature")
                if user and user[4]:
                    registered_sig = bytes_to_image(user[4])
                    st.image(registered_sig, width=300)
                
            with col2:
                st.markdown("### Draw Your Signature")
                st.info("👉 Draw your signature on the canvas below")
                
                canvas_result = st_canvas(
                    fill_color="rgba(255, 255, 255, 0)",
                    stroke_width=3,
                    stroke_color="#000000",
                    background_color="#FFFFFF",
                    height=300,
                    width=400,
                    drawing_mode="freedraw",
                    key="canvas",
                )
            
            st.markdown("---")
            
            col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
            
            with col_btn1:
                verify_button = st.button("🔍 Verify Signature", type="primary")
            
            with col_btn2:
                clear_button = st.button("🗑️ Clear Canvas")
            
            if verify_button:
                if canvas_result.image_data is None or np.sum(canvas_result.image_data) == 0:
                    st.error("❌ Please draw a signature on the canvas!")
                else:
                    with st.spinner("🔄 Verifying signature..."):
                        # Preprocess images
                        drawn_sig = canvas_result.image_data[:, :, :3]
                        drawn_sig_processed = preprocess_signature(drawn_sig)
                        
                        registered_sig_processed = preprocess_signature(registered_sig)
                        
                        # Predict similarity
                        similarity_score = model.predict([registered_sig_processed, drawn_sig_processed], verbose=0)[0][0]
                        
                        # Threshold for verification
                        threshold = 0.5
                        is_genuine = similarity_score > threshold
                        result = "GENUINE" if is_genuine else "FORGERY"
                        
                        # Save to database
                        save_verification_result(user_id, float(similarity_score), result)
                        
                        # Display results
                        st.markdown("---")
                        st.markdown("### 📊 Verification Results")
                        
                        col_res1, col_res2, col_res3 = st.columns(3)
                        
                        with col_res1:
                            st.metric("Similarity Score", f"{similarity_score:.3f}")
                        
                        with col_res2:
                            st.metric("Threshold", f"{threshold:.2f}")
                        
                        with col_res3:
                            if is_genuine:
                                st.success(f"✅ {result}")
                            else:
                                st.error(f"❌ {result}")
                        
                        # Progress bar visualization
                        st.progress(float(similarity_score))
                        
                        if is_genuine:
                            st.markdown('<div class="success-box"><strong>✅ Verification Successful!</strong><br>The signature matches the registered signature.</div>', unsafe_allow_html=True)
                            st.balloons()
                        else:
                            st.markdown('<div class="error-box"><strong>❌ Verification Failed!</strong><br>The signature does not match the registered signature.</div>', unsafe_allow_html=True)

# VIEW USERS PAGE
elif page == "👥 View Users":
    st.markdown("## Registered Users")
    
    users = get_all_users()
    
    if not users:
        st.info("ℹ️ No users registered yet.")
    else:
        st.markdown(f"**Total Users:** {len(users)}")
        
        for user in users:
            with st.expander(f"👤 {user[1]} - {user[2]}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**User ID:** {user[0]}")
                    st.markdown(f"**Name:** {user[1]}")
                    st.markdown(f"**Email:** {user[2]}")
                    st.markdown(f"**Phone:** {user[3] if user[3] else 'N/A'}")
                    st.markdown(f"**Registration Date:** {user[4]}")
                
                with col2:
                    # Get signature image
                    user_full = get_user_by_email(user[2])
                    if user_full and user_full[4]:
                        sig_img = bytes_to_image(user_full[4])
                        st.image(sig_img, caption="Registered Signature", width=200)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>🔐 Secure Digital Signature Verification System | Powered by Deep Learning</p>
    </div>
""", unsafe_allow_html=True)