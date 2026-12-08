# Design Document — SymptoScan

SymptoScan is a web application for symptom-based disease prediction and online doctor consultations. It combines a React frontend, a Django REST Framework backend, a scikit-learn prediction model, and Razorpay payment integration.

This document describes the design reported in the supplied project analysis. Code references identify relevant files; implementation details should be checked against the repository before treating this document as a verified code audit.

## Domain Language

| Term | Meaning |
| --- | --- |
| Patient | A user who requests predictions and books consultations. |
| Doctor | A user with a doctor profile, specialization, and consultation fee. |
| Admin | A user with administrative access. |
| Prediction | A disease prediction generated from submitted symptoms, with a confidence score and a stored history entry. |
| Consultation | A booking connecting a patient and doctor, with associated payment and chat functionality. |
| Doctor profile | Doctor-specific information associated with a user account. |

## Five Core Product Behaviors

### 1. Role-Based Access

The application distinguishes patients, doctors, and admins. Frontend route guards control navigation, while backend authentication, permissions, and role checks control access to protected operations.

**Relevant files:** `frontend/src/app/App.tsx`, `backend/users/models.py`, and domain-specific backend views.

### 2. Symptom-Based Prediction and History

The prediction endpoint processes symptom input using a trained machine learning model. The prediction flow returns a disease result with confidence information and supports prediction history.

Offline model training is separated from request handling. The current prediction view remains coupled to model files, pandas, and scikit-learn prediction calls.

**Relevant files:** `backend/prediction/views.py` and `backend/prediction/train_model.py`.

### 3. Doctor Profiles and Consultation Booking

Doctor profiles contain information such as specialization and consultation fee. A user-creation signal creates the associated doctor profile. The consultation module handles booking-related operations.

**Relevant files:** `backend/users/models.py`, `backend/users/serializers.py`, and `backend/consultation/views.py`.

### 4. Payment-Enabled Consultations

Consultation views integrate Razorpay order creation and payment verification. The supplied analysis also describes a simulated payment fallback that the frontend handles separately from live payments.

**Relevant files:** `backend/consultation/views.py` and the frontend `DoctorListingPage.tsx` component.

### 5. Consultation Chat and Session Lifecycle

The consultation module supports sending and retrieving messages, checking session expiration, and following consultation renewal relationships. The supplied analysis describes an `ACTIVE` to `EXPIRED` transition and automatic bot replies.

**Relevant file:** `backend/consultation/views.py`.

## Three Design Decisions

### 1. Separate Features into Domain Modules

**Principle:** Separation of concerns and Single Responsibility.

The backend separates identity and user management (`users`), prediction and history (`prediction`), and booking, payment, and chat (`consultation`). Project configuration and routing live in `backend/core/`.

Within the Django apps, models, serializers, views, and routes have distinct roles. The frontend separates pages, reusable UI components, route guards, and API configuration.

**Why it helps:** Changes can be located within a relevant feature area, and shared UI elements can be reused across pages.

**Current limitation:** Some consultation views and frontend pages still combine several responsibilities. Extracting application services and shared frontend API logic is a proposed improvement.

### 2. Extend Established Framework Contracts

**Principle:** Open/Closed and Liskov Substitution.

The custom user model and manager build on Django authentication classes. Registration extends Djoser's serializer, and pagination extends Django REST Framework's pagination class. A `post_save` signal adds doctor-profile creation to the user lifecycle.

**Relevant files:** `backend/users/models.py`, `backend/users/serializers.py`, and `backend/users/views.py`.

**Why it helps:** Project-specific behavior can be added through framework extension points while retaining compatibility with existing authentication and API features.

**Current limitation:** Hardcoded role branches and payment-provider logic still require modifications when supported behavior changes. Configurable policies and payment adapters are proposed improvements.

### 3. Use Framework Abstractions for Persistence and Authentication

**Principle:** Reduce coupling through established abstractions.

Django's ORM provides database access. Model relationships use `settings.AUTH_USER_MODEL` where described in the supplied analysis, and protected views use framework authentication and permission mechanisms. Environment-based configuration supplies database, secret, and frontend API settings.

**Relevant files:** `backend/core/settings.py`, prediction and consultation model files, and `frontend/src/app/utils/api.ts`.

**Why it helps:** Application code can use framework facilities instead of implementing database access and token validation from scratch. Environment configuration supports deployment-specific settings.

**Current limitation:** Configuration alone does not establish dependency inversion. Payment views directly use Razorpay, prediction views directly load and invoke model artifacts, and frontend pages directly use Axios and local storage. Dedicated payment, prediction, and API-client interfaces are proposed improvements.

## Architectural Structure

```mermaid
flowchart TD
    U[Patient / Doctor / Admin] --> F[React frontend]
    F -->|REST API requests| A[Django REST Framework]
    A --> US[Users module]
    A --> PR[Prediction module]
    A --> CO[Consultation module]
    US --> ORM[Django ORM]
    PR --> ORM
    CO --> ORM
    ORM --> DB[(Configured database)]
    PR --> ML[Trained scikit-learn model]
    CO --> PAY[Razorpay integration]
```

### Frontend

- `frontend/src/app/App.tsx`: application routes and role-aware route guards.
- `frontend/src/app/pages/`: feature screens and dashboards.
- `frontend/src/app/components/ui/`: reusable UI primitives.
- `frontend/src/app/utils/api.ts`: API base URL configuration.

### Backend

- `backend/core/`: Django settings and project routing.
- `backend/users/`: user accounts, roles, doctor profiles, and related APIs.
- `backend/prediction/`: prediction endpoints, history, and offline model training.
- `backend/consultation/`: bookings, payments, messaging, and consultation lifecycle handling.

### Current Boundary

The project has feature-level and framework-level separation. It does not yet have the strict domain/application/adapter boundary described in the Save Bite reference: some views directly depend on payment SDKs, model formats, and business logic.

## SOLID Design Review

These are existing features and improvement opportunities, rather than a claim of complete SOLID compliance.

| Principle | Existing Design Features | Proposed Improvement |
| --- | --- | --- |
| Single Responsibility | Separate user, prediction, and consultation modules; reusable UI components. | Extract payment and chat services; centralize frontend API calls. |
| Open/Closed | Serializer inheritance, user-creation signals, and configurable route guards. | Introduce extensible role policies and payment strategies. |
| Liskov Substitution | Custom classes use Django, Djoser, and DRF extension contracts. | Define consistent contracts for interchangeable implementations, including live and simulated payments. |
| Interface Segregation | Domain-specific endpoints and a focused doctor serializer. | Consider separate patient and doctor registration schemas. |
| Dependency Inversion | ORM, configurable user-model references, and framework authentication. | Introduce payment, predictor, and frontend API-client abstractions. |

Different live and simulated payment payloads do not, by themselves, prove an LSP violation. Likewise, optional doctor fields in a shared serializer do not, by themselves, prove an ISP violation.

## Prioritized Improvements

1. Extract consultation business logic from views into services, keeping HTTP handling focused on requests and responses.
2. Define a payment gateway interface with live and simulated implementations using a consistent result structure.
3. Encapsulate model loading and inference behind a predictor interface.
4. Centralize Axios configuration, authentication headers, and API error handling.
5. Review role policies and registration schemas as additional roles and workflows are introduced.

## AI Use

This design document was drafted with assistance from OpenAI Codex using the supplied SymptoScan analysis and the Save Bite design-document structure.

The repository was not independently inspected during preparation. No claims are made here about AI tools used to implement SymptoScan, historical design changes, or rejected AI suggestions because that information was not provided.
