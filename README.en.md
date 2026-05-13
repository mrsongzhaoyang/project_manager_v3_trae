# Project Manager V3

A full-stack project management system built with Django 3.2 + Vue 3 + Vite, supporting project management, task boards, file management, activity logs, and more.

## Technology Stack

### Backend
- **Django 3.2** - Python web framework
- **SQLite** - Development database (can switch to MySQL in production)
- **djangorestframework** - RESTful API
- **Simple JWT** - Token-based authentication

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Build tool
- **Pinia** - State management
- **Vue Router** - Routing management
- **Tailwind CSS** - Styling framework

## Features

| Module | Features |
|--------|----------|
| 🔐 Authentication | Registration, login, logout, token refresh, password change |
| 👤 User | Profile management, avatar update |
| 📊 Dashboard | Project statistics, task overview, recent activities |
| 📁 Projects | CRUD operations, member management, invite members |
| 📋 Tasks | Board view, list view, task comments |
| 📂 Files | File upload/download, category management |
| 📝 Logs | Activity logging, export to Excel/PDF |
| 🔔 Notifications | In-app notifications, read/unread status |
| ⚙️ Admin | Platform permission management, user management (superuser) |

## Project Structure

```
├── backend/                 # Django backend
│   ├── accounts/          # User authentication module
│   ├── projects/          # Project management module
│   ├── tasks/            # Task management module
│   ├── pm_files/         # File management module
│   ├── notifications/   # Notifications module
│   ├── auditlog/         # Activity log module
│   ├── core/            # Core features (dashboard, search, permissions)
│   └── config/          # Configuration files
│
├── frontend/              # Vue 3 frontend
│   ├── src/
│   │   ├── api/         # API client
│   │   ├── components/  # Shared components
│   │   ├── views/       # Page views
│   │   ├── stores/     # Pinia state
│   │   ├── router/     # Routing configuration
│   │   └── utils/      # Utility functions
│   └── public/          # Static assets
│
├── docker-compose.yml    # Docker Compose configuration
├── start.sh             # One-click startup script
└── deploy-guide-centos8-mysql.md  # Deployment guide
```

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 20+
- Git

### Backend Startup

```bash
# Enter backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

Backend runs at http://localhost:8000

### Frontend Startup

```bash
# Enter frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at http://localhost:5173

### Docker Startup (Recommended)

```bash
# One-click startup
chmod +x start.sh
./start.sh
```

Access http://localhost to view the system.

## Environment Variables

### Backend `.env`

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_ENGINE=django.db.backends.sqlite3
```

### Frontend `.env.development`

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## API Documentation

For detailed API specifications, refer to [api-documentation.md](api-documentation.md)

For database design, refer to [database-design.md](database-design.md)

For frontend development documentation, refer to [frontend_development_doc.md](frontend_development_doc.md)

## Deployment Notes

SQLite is used in development; MySQL is recommended for production.

For detailed deployment steps, refer to [deploy-guide-centos8-mysql.md](deploy-guide-centos8-mysql.md)

### Docker Production Deployment

```bash
# Build image
docker build -t pm-v3 backend/

# Start with Docker Compose
docker compose up -d
```

## Testing

```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests
cd frontend
npm run test
```

## License

MIT License

## Contribution Guidelines

Issues and Pull Requests are welcome!

---

Get started managing your team collaboration now! 🚀