# ✍️ Signature Verification — Siamese Neural Network

A real-time handwritten signature verification system powered by a **Siamese Neural Network**. Register users with reference signatures, then verify new signatures against the stored originals through an interactive drawing canvas — all inside a Streamlit web app.

---

## Features

| Feature | Description |
|---|---|
| **Siamese CNN** | Twin convolutional networks compare signature embeddings and output a similarity score |
| **Live Canvas** | Draw-to-verify via `streamlit-drawable-canvas` — no scanner needed |
| **User Registry** | SQLite-backed registration with name, email, phone & signature image |
| **Audit Trail** | Every verification attempt is logged with timestamp, score & verdict |
| **Threshold Gate** | Similarity ≥ 0.50 → ✅ Genuine · < 0.50 → ❌ Forgery |

---

## Tech Stack

- **Deep Learning** — TensorFlow / Keras (Siamese Network with contrastive loss)
- **Computer Vision** — OpenCV, Pillow
- **Frontend** — Streamlit + streamlit-drawable-canvas
- **Database** — SQLite3
- **Language** — Python 3.9+

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/signatureverification.git
cd signatureverification
pip install -r requirements.txt
```

> **Dependencies:** `streamlit`, `opencv-python`, `numpy`, `Pillow`, `tensorflow`, `streamlit-drawable-canvas`

### 2. Add the model

Place your trained Siamese model file in the project root:

```
signatureverification/
├── siamese_signature_model.h5   ← required
├── sign_main.py
└── README.md
```

> **Don't have a model?** Train one on the [CEDAR](https://cedar.buffalo.edu/NIJ/data/) or [GPDS](https://www.gpds.ulpgc.es/) signature datasets. The app expects a Keras model that accepts two `(1, 128, 128, 1)` grayscale inputs and returns a similarity score in `[0, 1]`.

### 3. Run

```bash
streamlit run sign_main.py
```

Open **http://localhost:8501** and you're live.

---

## How It Works

```
┌──────────────┐       ┌──────────────┐
│  Registered  │       │   New (drawn │
│  Signature   │       │   on canvas) │
└──────┬───────┘       └──────┬───────┘
       │                      │
       ▼                      ▼
   Grayscale → Resize 128×128 → Normalize [0,1]
       │                      │
       └──────────┬───────────┘
                  ▼
        ┌──────────────────┐
        │  Siamese Network │
        │  (twin CNNs)     │
        └────────┬─────────┘
                 ▼
          Similarity Score
           ≥ 0.50 → GENUINE
           < 0.50 → FORGERY
```

1. **Register** — Upload a reference signature image along with user details.
2. **Verify** — Select a user, draw on the canvas, hit *Verify*.
3. **Result** — The model returns a similarity score; the system logs the outcome.

---

## Project Structure

```
signatureverification/
├── sign_main.py                  # Streamlit app (UI + model inference + DB)
├── siamese_signature_model.h5    # Trained Keras model (not tracked in git)
├── signatures.db                 # Auto-created SQLite database (not tracked)
├── .devcontainer/                # VS Code Dev Container config
│   └── devcontainer.json
└── README.md
```

---

## Dataset References

The model can be trained on publicly available offline signature datasets:

- **CEDAR** — [cedar.buffalo.edu](https://cedar.buffalo.edu/NIJ/data/)
- **GPDS** — [gpds.ulpgc.es](https://www.gpds.ulpgc.es/)
- **BHSig260** — Bengali & Hindi offline signatures

---

## Roadmap

- [ ] Add `requirements.txt` with pinned versions
- [ ] Include a pre-trained model or training notebook
- [ ] Support image upload as an alternative to canvas drawing
- [ ] Deploy on Streamlit Community Cloud
- [ ] Add multi-signature enrollment per user

---

## License

This project is open-source. Feel free to fork, improve, and share.
