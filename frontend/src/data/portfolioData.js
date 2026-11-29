// Every c: (corporate) / m: (meme) pair, quote and Polaroid lives here.
export const links = {
  github: 'https://github.com/VishalLa',
  linkedin: 'https://www.linkedin.com/in/vishal-ladoiya-13bb45307/',
  kaggle: 'https://www.kaggle.com/vishalladoiya',
  email: 'vishalladoiya.work@gmail.com',
}
export const finsyncDemo = {
  url: 'https://bank-rec-frontend.vercel.app',
  username: '',
  password: '',
}
export const hero = {
  name: 'Vishal Ladoiya',
  title: {
    c: 'ML, backend and agentic AI engineer', 
    m: 'I teach GPUs to think, then sit in a lawn chair' 
  },
  sub: {
    c: 'Final-year B.Tech Computer Engineering, J.C. Bose University, 8.00 CGPA. Looking for internships and full-time roles.', 
    m: 'Final-year student. Runs on caffeine and a GP2 engine. Open to internships, relocation and pit stops.' 
  },
  cta: {
    c: 'Download resume', 
    m: 'Grab the resume (no penalty)' 
  },
}
export const experience = {
  role: 'Data Analytics & MLOps Intern, Echelon Edge (Jan-Mar 2026)',
  items: [
    { 
      c: 'Forecast traffic across 25 camera nodes with LightGBM, XGBoost and Prophet (MAE 0.003).', 
      m: 'Predicted traffic at 25 cameras with 0.003 MAE. Simply lovely.' 
    },
    { 
      c: 'Built adaptive signal control that cut simulated wait time by 75%.', 
      m: 'Traffic lights now think. Wait time -75%. Must be the water.' 
    },
    { 
      c: 'Built a FAISS + Kubeflow RAG chatbot that cut query time by 80%.', 
      m: 'RAG chatbot: queries 80% faster. GP2 engine retired.' 
    },
  ],
}
export const projects = [
  {
    name: 'FinSync — Bank Reconciliation and Accounting Platform', 
    tech: ['Vue 3', 'Vite', 'Pinia', 'Tailwind CSS', 'Python', 'Flask', 'Celery', 'Redis', 'PostgreSQL', 'SQLAlchemy', 'Ollama', 'PaddleOCR'], 
    url: 'https://github.com/VishalLa/finsync-backend',
    c: 'A bank reconciliation and accounting app with staged transaction matching, PDF/OCR ingestion, background workers, and workflows for ledgers, GST, and TDS reporting.',
    m: 'Bank statements and ledgers finally meet. Reconciliation: less staring at spreadsheets, more green lights.' 
  },
  {
    name: 'Music Genre Classification with Deep Learning', 
    tech: ['Python', 'PyTorch', 'torchaudio', 'Hugging Face Transformers', 'Audio Spectrogram Transformer', 'Wav2Vec2', 'MERT', 'CRNN', 'FastAPI', 'librosa', 'scikit-learn', 'Weights & Biases'], 
    url: 'https://github.com/VishalLa/dl-genAI-project',
    c: 'An audio classification project exploring CRNN, AST, Wav2Vec2, and MERT models, with song-level evaluation, an AST/Wav2Vec2 ensemble, and a FastAPI prediction endpoint.',
    m: 'Ten genres, several model families, and one playlist that keeps asking for another validation run.' 
  },
  { 
    name: 'Local Coding Agent', 
    tech: ['Python', 'LangGraph', 'LangChain', 'Ollama', 'OpenRouter', 'SambaNova', 'Groq', 'Pydantic', 'SQLAlchemy', 'PostgreSQL', 'Celery', 'Redis', 'Docker', 'BM25'], 
    url: 'https://github.com/VishalLa/backend-agent',
    c: 'A specialist coding assistant for backend, ML, Git, and algorithms tasks. It combines provider fallbacks, repository-aware search, approval gates, and optional worktree and Docker isolation.',
    m: 'Four specialist agents, one pit wall, and a confirmation light before the dangerous buttons.' 
  },
  { 
    name: 'FlowMatrix — Transaction Graph Analytics and Fraud Detection', 
    tech: ['Python', 'FastAPI', 'Vue 3', 'NetworkX', 'pandas', 'NumPy', 'SciPy', 'scikit-learn', 'SQLAlchemy', 'PostgreSQL', 'sentence-transformers', 'FAISS', 'PyTorch', 'Pinia', 'Vite'], 
    url: 'https://github.com/VishalLa/6th-sem-project',
    c: 'A transaction analysis platform that builds account graphs, flags suspicious patterns, scores accounts and fraud rings, and lets analysts explore tenant-scoped results in a dashboard.',
    m: 'A suspicious transaction gets a whole network diagram. Even the money has to explain its racing line.' 
  },
  { 
    name: 'MathAI-Prototype', 
    tech: ['Python', 'PyTorch', 'PySide6', 'Qt', 'FastAPI', 'Uvicorn', 'OpenCV', 'NumPy', 'scikit-learn'], 
    url: 'https://github.com/VishalLa/MathAI-Prototype',
    c: 'A desktop math whiteboard that segments handwritten symbols and recognizes digits and arithmetic operators with a PyTorch CNN, plus a FastAPI prediction prototype.',
    m: 'Write the equation by hand; let the CNN take the qualifying lap.' 
  },
  { 
    name: 'Trekking Management Application', 
    tech: ['Vue 3', 'JavaScript', 'Flask', 'Python', 'SQLAlchemy', 'SQLite', 'Redis', 'Celery', 'JWT', 'Bootstrap', 'Axios', 'Chart.js'], 
    url: 'https://github.com/VishalLa/Trekking-Management-Application-Mad2-project',
    c: 'A role-based trekking platform where trekkers discover and book trips while staff and administrators manage assignments, operations, and reports through separate portals.',
    m: 'Treks, bookings, staff, reports. The only thing not scheduled is the weather.' 
  },
  { 
    name: 'Hospital Management System', 
    tech: ['Python', 'Flask', 'Flask-RESTful', 'Flask-SQLAlchemy', 'SQLite', 'Flask-Login', 'Flask-Bcrypt', 'Flask-WTF', 'Jinja2', 'APScheduler', 'HTML', 'CSS', 'JavaScript'], 
    url: 'https://github.com/VishalLa/23f2003086_MAD1-project--Hospital-Management-System-',
    c: 'A role-based hospital web app for administrators, doctors, and patients to manage departments, doctor availability, appointments, and treatment history.',
    m: 'Appointments, availability, treatment records: a well-run pit wall for a hospital.' 
  },
]
export const tires = [
  { 
    name: 'Softs', 
    note: 'Daily drivers', 
    cls: 'bg-red-500 text-white', 
    skills: ['Python', 'PyTorch', 'FastAPI', 'Flask', 'SQLAlchemy', 'PostgreSQL', 'Docker', 'LangChain', 'LangGraph'] 
  },
  { 
    name: 'Mediums', 
    note: 'Workhorses', 
    cls: 'bg-yellow-300', 
    skills: ['LightGBM', 'XGBoost', 'Prophet', 'FAISS', 'Celery', 'Redis', 'Kubeflow', 'NetworkX'] 
  },
  {
     name: 'Hards', 
     note: 'Fundamentals', 
     cls: 'bg-white', 
     skills: ['Java', 'SQL', 'JavaScript', 'Linux', 'Git', 'Power BI'] 
  },
]
export const margin = {
   c: 'Note to self: ship small, measure, then ship again.', 
   m: 'Note to self: never deploy on Friday (ask Lando).' 
}
export const contact = {
   c: 'Open to internships and full-time roles. Say hello.', 
   m: 'Pit wall is open. Radio me.' 
}
export const polaroids = [
  { 
    src: '/memes/corporate-shinchan.png', 
    caption: 'Me in my 20s walking into corporate standup', 
    tilt: -1 
  },
  {
    src: '/memes/banana-nanami.jpeg', 
    caption: 'Clocking out at 5:00 PM sharp (Banana Nanami approves)', 
    tilt: 1 
  },
  { 
    src: '/memes/fa9.jpg', 
    caption: 'Me after my pipeline finishes training (Alonso São Paulo lawn chair vibes)', 
    tilt: -1 
  },
]
export const mockAnswers = {
  professional: ['I build ML pipelines, RAG chatbots and FastAPI backends. Connect the backend to get live answers.', 'FinSync is the project I am proudest of: a 5-stage reconciliation engine with a local LLM.'],
  sarcastic: ['Ah yes, a question. Backend is offline, so imagine a brilliant answer. Simply lovely.', 'We are checking... (the backend URL is not connected yet).'],
}
