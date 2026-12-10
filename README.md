# GigBridge
### A Full-Stack Freelance Services Marketplace

**Python · Java 21 · Spring Boot · MySQL · REST APIs**

GigBridge is a desktop-based freelance marketplace that connects clients with independent service providers through a unified platform. It provides dedicated buyer and seller workflows for discovering services, publishing gigs, managing professional portfolios, and handling orders.

Built with a Python desktop frontend and a Java Spring Boot backend, GigBridge demonstrates cross-language application integration, RESTful API development, relational database management, and layered software architecture.

**Project Status:** Active Development

---

## Overview

Freelance marketplaces require more than service listings. They need structured workflows for discovering services, managing sellers, and coordinating customer orders.

GigBridge brings these workflows together in one application.

The platform is designed around two primary user roles:

- **Buyers:** Discover freelance services, explore gig details, and place orders.
- **Sellers:** Publish services, manage gig listings, maintain professional profiles, and showcase portfolio work.

The application is being developed incrementally, with a focus on maintainable architecture, reliable backend operations, and a clean user experience.

## Core Features

### Marketplace
- Browse available freelance services.
- Explore gig descriptions, categories, and pricing.
- View individual gig details.

### Buyer Experience
- Access the marketplace through a buyer interface.
- Discover available seller services.
- Place orders for freelance gigs.
- Interact with order management functionality.

### Seller Workspace
- Create and publish service listings.
- Edit and manage existing gigs.
- Maintain seller profiles and professional skills.
- Add portfolio items and showcase work.
- Manage incoming orders.

### Technical Capabilities
- Independent frontend and backend applications.
- REST API communication using HTTP and JSON.
- Layered backend organization.
- Persistent relational data storage.
- Modular development structure.

---

## Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Desktop Frontend | Python | Application interface and user interactions |
| GUI Framework | CustomTkinter | Desktop UI components |
| Backend | Java 21 | Application logic and API processing |
| Backend Framework | Spring Boot 3.3.5 | REST API development |
| API Communication | REST / HTTP | Frontend-backend integration |
| Data Exchange | JSON | Structured request and response data |
| Database | MySQL | Persistent application data |
| Persistence | Spring Data JPA | Object-relational database operations |
| Build System | Apache Maven | Backend dependency and build management |
| HTTP Client | Python Requests | API communication from the frontend |
| Image Processing | Pillow | Image handling in the Python application |

---

## System Architecture

GigBridge follows a **three-tier client-server architecture**, separating the presentation, application, and data responsibilities.

```text
┌──────────────────────────────────────┐
│          PRESENTATION LAYER          │
│                                      │
│       Python + CustomTkinter         │
│                                      │
│  Buyer Interface  |  Seller Interface│
└───────────────────┬──────────────────┘
                    │
                    │ REST APIs
                    │ HTTP + JSON
                    ▼
┌──────────────────────────────────────┐
│          APPLICATION LAYER           │
│                                      │
│          Java + Spring Boot          │
│                                      │
│  ┌────────────┐  ┌────────────────┐  │
│  │ Controller │─▶│ Service Layer  │  │
│  └────────────┘  └───────┬────────┘  │
│                          │           │
│                   ┌──────▼───────┐   │
│                   │  Repository  │   │
│                   └──────┬───────┘   │
└──────────────────────────┼───────────┘
                           │
                           │ Spring Data JPA
                           ▼
┌──────────────────────────────────────┐
│             DATA LAYER               │
│                                      │
│                MySQL                 │
│                                      │
│       Users · Gigs · Orders          │
└──────────────────────────────────────┘
```

### Architecture Breakdown

**1. Presentation Layer — Python**

The desktop application is developed using Python and CustomTkinter. It handles graphical interfaces, user interactions, marketplace browsing, and communication with backend APIs.

**2. Application Layer — Java Spring Boot**

The backend exposes REST endpoints and processes application requests.

Its responsibilities are separated into:

- **Controller:** Receives and handles HTTP requests.
- **Service:** Contains application business logic.
- **Repository:** Performs database operations through Spring Data JPA.

**3. Data Layer — MySQL**

MySQL provides persistent storage for application data, including user information, gig listings, seller details, and orders.

### Cross-Language Integration

The Python and Java applications run independently and communicate through REST APIs.

1. Python sends HTTP requests using the Requests library.
2. Spring Boot receives requests through REST controllers.
3. Application logic processes the requested operation.
4. Spring Data JPA communicates with MySQL.
5. The backend returns a JSON response.
6. Python processes the response and updates the desktop interface.

This approach enables communication between two different programming languages without directly coupling their source code.

---

## Project Structure

```text
GigBridge/
│
├── frontend/
│   ├── main.py
│   ├── api_client.py
│   └── ...
│
├── backend/
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/
│   │   │   └── resources/
│   │   └── test/
│   └── pom.xml
│
├── storage/
│   └── uploads/
│
├── README.md
└── .gitignore
```

---

## Getting Started

### Prerequisites

Make sure the following tools are installed:

- Python 3.x
- Java Development Kit (JDK) 21
- Apache Maven
- MySQL Server
- Git

### 1. Clone the repository

```bash
git clone https://github.com/DwarakanathG/GigBridge.git
cd GigBridge
```

### 2. Configure the database

Create the application database in MySQL:

```sql
CREATE DATABASE gigbridge_db;
```

Configure the backend database connection using your local database settings.

Keep credentials outside source control. The backend uses the `DB_PASSWORD` environment variable for the database password.

### 3. Start the backend

Open a terminal:

```powershell
cd backend

$env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"

mvn spring-boot:run
```

The backend is configured to run locally on port `8080`.

### 4. Set up the frontend

Open a second terminal:

```powershell
cd frontend

py -m venv venv

.\venv\Scripts\python.exe -m pip install customtkinter pillow requests
```

### 5. Launch the application

```powershell
.\venv\Scripts\python.exe main.py
```

Ensure MySQL and the Spring Boot backend are running before launching the frontend.


## Development Roadmap

GigBridge is being developed with a long-term vision of becoming a more complete freelance services platform.

| Version | Planned Development |
|---|---|
| **1.0 — Core Marketplace** | Buyer and seller workflows, gig management, profiles, portfolios, and orders |
| **1.1 — Marketplace Enhancements** | Service packages, pricing tiers, improved search, and order lifecycle improvements |
| **2.0 — Secure Transactions** | Payment gateway integration, transaction tracking, stronger authentication, and backend authorization |
| **2.1 — Communication** | Real-time messaging, notifications, and improved user interaction |
| **3.0 — Intelligent Marketplace** | AI-assisted service discovery, recommendations, and seller analytics |
| **3.1 — Production Readiness** | Automated testing, deployment, monitoring, and performance improvements |

*Roadmap items represent planned work and are not claims of currently implemented functionality.*

## Engineering Focus

The project provides hands-on development experience in:

- Object-oriented programming with Python and Java.
- Cross-language integration through REST APIs.
- Client-server and layered architecture.
- Backend development using Spring Boot.
- Relational database design and persistence.
- CRUD operations and application workflows.
- Desktop GUI development.
- Version control and iterative software development.

## Author

**Dwarakanath G**

Computer Science and Engineering  
SRM Institute of Science and Technology

- GitHub: [DwarakanathG](https://github.com/DwarakanathG)


*GigBridge is an independently developed software project inspired by the freelance marketplace domain. It is not affiliated with Fiverr or any other marketplace.*
