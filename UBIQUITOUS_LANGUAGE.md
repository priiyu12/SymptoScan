# Ubiquitous Language: SymptoScan
**Document Version:** 1.0.0  
**Status:** Approved / Active Baseline  
**Target Repository:** `SymptoScan`  
**Domain:** Digital Health, Preliminary Medical Assessment & Teleconsultation  

---

## 1. Executive Summary & Purpose

The purpose of this document is to establish a rigorous, unambiguous **Ubiquitous Language** for **SymptoScan**, following Domain-Driven Design (DDD) principles. 

Many individuals experience physical symptoms but struggle to identify what those symptoms indicate, especially when immediate clinical access is constrained. Searching symptoms online frequently yields contradictory, alarming, or unverified information, while traditional medical consultations require significant logistical time.

**SymptoScan** bridges this gap by providing an accessible, intelligent, and user-friendly preliminary health assessment platform. By leveraging Machine Learning (ML), SymptoScan analyzes multi-symptom inputs to predict potential diseases, maintains an immutable assessment history, provides role-based access for patients, doctors, and administrators, facilitates real-time doctor teleconsultation, and supports secure online payments.

All team members—including software engineers, ML researchers, product owners, medical advisors, and external stakeholders—must use the terms defined in this document consistently across:
- Source code (classes, variables, functions, and database schemas)
- REST/WebSocket API endpoints and payloads
- User Interface (UI) copy and UX flows
- Architecture diagrams, documentation, and sprint backlog items

---

## 2. Bounded Contexts & Domain Architecture

SymptoScan is organized into distinct subdomains and bounded contexts to maintain clean architectural boundaries:

```
+---------------------------------------------------------------------------------------+
|                                      SYMPTOSCAN                                       |
+---------------------------------------------------------------------------------------+
|  [Core Domain]                                                                        |
|  - Symptom Analysis & ML Disease Prediction Context                                   |
+---------------------------------------------------------------------------------------+
|  [Supporting Domains]                                                                 |
|  - Doctor Teleconsultation & Appointment Booking Context                              |
|  - Real-Time Communication (Chat & Attachment) Context                                |
|  - Identity & Role-Based Access Control (RBAC) Context                                |
+---------------------------------------------------------------------------------------+
|  [Generic Domains]                                                                    |
|  - Payment Gateway & Transaction Billing Context                                      |
|  - Notification & Alert Context                                                       |
|  - Audit, Security & Compliance Context                                               |
+---------------------------------------------------------------------------------------+
```

---

## 3. Actor & Role Definitions

| Term | Formal Definition | Permitted Synonyms | Prohibited / Ambiguous Terms |
| :--- | :--- | :--- | :--- |
| **Patient** | An authenticated end-user who inputs symptoms to obtain a preliminary disease prediction, reviews historical assessments, books consultations, and communicates with verified doctors. | Registered User, Health Seeker | *Customer*, *Client*, *Buyer* |
| **Doctor** | A licensed medical practitioner whose professional credentials have been vetted and approved by an Administrator, authorized to set availability, conduct teleconsultations, and advise patients. | Healthcare Provider, Practitioner, Physician | *Vendor*, *Seller*, *Specialist (as generic role)* |
| **Administrator (Admin)** | A privileged platform operator responsible for auditing doctor credentials, managing platform configurations, monitoring system metrics, and ensuring governance. | Platform Admin, System Administrator | *Superuser*, *Manager* |
| **Guest / Visitor** | An unauthenticated person who browses public-facing landing pages and educational content prior to registration or sign-in. | Anonymous User | *Patient*, *User* |

---

## 4. Ubiquitous Language Glossary by Bounded Context

### 4.1. Identity, Profiles & Role-Based Access Control (RBAC)

- **Account:** The core digital identity credential containing authentication details (email/username, salted password hash, multi-factor status) and assigned platform roles.
- **Role-Based Access Control (RBAC):** The authorization paradigm that restricts resource access, API routes, and UI actions based on whether the actor possesses `ROLE_PATIENT`, `ROLE_DOCTOR`, or `ROLE_ADMIN`.
- **Patient Profile:** The demographic and medical profile associated with a Patient, including age, gender, emergency contacts, allergy notes, and blood group.
- **Doctor Profile:** The professional profile of a Doctor including medical license number, verified degrees, clinical specialization, years of experience, biographical summary, and active verification status.
- **Doctor Verification / Accreditation:** The administrative workflow through which an Administrator inspects submitted medical credentials, approves or rejects the doctor's license, and enables consultation privileges.
- **Verification Status:** An enumeration reflecting a Doctor's credential evaluation state: `PENDING_REVIEW`, `VERIFIED`, `REJECTED`, or `SUSPENDED`.

---

### 4.2. Core Domain: Symptom Analysis & Machine Learning Prediction

- **Symptom:** A standardized, discrete clinical indicator or manifestation self-reported by a patient (e.g., *headache*, *nausea*, *joint pain*, *high fever*).
- **Symptom Catalog / Checklist:** The curated, system-wide controlled vocabulary of recognizable symptoms available for selection in the user interface.
- **Symptom Severity / Duration:** Metadata qualifying a symptom, such as mild/moderate/severe rating or elapsed duration in days.
- **Prediction Request:** The immutable payload submitted by a Patient containing a selected set of symptoms and demographic context passed to the Machine Learning inference pipeline.
- **Machine Learning Model (ML Engine):** The trained algorithmic classifier (e.g., Random Forest, Gradient Boosting, Deep Neural Network) deployed as an inference service to calculate disease probabilities based on input symptom feature vectors.
- **Disease Prediction:** The probabilistic output produced by the ML Engine identifying the top candidate diseases matching the reported symptom pattern.
- **Confidence Score / Probability:** The normalized statistical value (e.g., percentage or float between `0.0` and `1.0`) indicating the model's likelihood estimate for a given predicted disease.
- **Preliminary Health Assessment:** The comprehensive summary generated by SymptoScan combining the patient's selected symptoms, the predicted disease(s), confidence scores, recommended precautions, and guidance on seeking professional consultation.
- **Medical Disclaimer:** A mandatory, legally binding advisory displayed prominently before and alongside all prediction results explicitly stating that *SymptoScan provides preliminary informational screening and is not a definitive clinical diagnosis or a replacement for an in-person medical evaluation*.
- **Prediction History / Assessment Log:** The chronological, persistent record of all preliminary health assessments requested by a Patient, allowing longitudinal review by the patient and shared doctors.

---

### 4.3. Doctor Consultation & Appointment Management

- **Consultation:** A scheduled or on-demand professional tele-health encounter between one Patient and one verified Doctor.
- **Appointment:** The reservation of a specific date and time block mutually agreed between a Patient and a Doctor for a Consultation.
- **Availability Schedule / Time Slot:** A discrete, bookable time interval (e.g., 30 minutes) published on a Doctor's calendar during which they are open to accept appointments.
- **Consultation Status:** The finite-state lifecycle of a consultation:
  - `REQUESTED`: Patient initiated booking; awaiting payment/confirmation.
  - `CONFIRMED`: Payment cleared and slot locked by Doctor.
  - `IN_PROGRESS`: Both parties are active in the consultation room.
  - `COMPLETED`: Consultation successfully concluded; summary/notes filed.
  - `CANCELLED`: Terminated prior to start by either party according to cancellation policy.
  - `NO_SHOW`: One or both parties failed to enter the consultation room within the grace period.
- **Consultation Fee:** The fixed monetary amount determined by the Doctor or platform tariff required to secure an appointment slot.
- **Clinical Summary / Consultation Note:** Post-consultation notes or observations securely logged by the Doctor for the Patient's medical record.

---

### 4.4. Real-Time Teleconsultation & Messaging

- **Consultation Room:** A secure, ephemeral, authenticated real-time communication space created exclusively for the scheduled Doctor and Patient.
- **Real-Time Chat:** Bidirectional, low-latency text and multimedia messaging operating over WebSockets / WebRTC within an active Consultation Room.
- **Chat Message:** An individual communication unit consisting of a sender ID, timestamp, delivery status, read receipt, and encrypted text payload.
- **Medical Attachment:** A digital asset (e.g., prior lab report, image of a skin rash, PDF of past prescription) uploaded into the chat room subject to antivirus screening and encryption at rest.
- **Session Lifecycle:** The strict boundary governing when a Consultation Room allows communication—automatically opening at appointment start time and sealing once the consultation is marked `COMPLETED`.

---

### 4.5. Billing & Online Payments

- **Payment Gateway:** The third-party PCI-DSS compliant payment processing service (e.g., Stripe, Razorpay, PayPal) handling credit cards, debit cards, UPI, or digital wallets.
- **Transaction:** The discrete financial ledger record recording money transfer associated with an appointment booking.
- **Payment Status:** State of financial settlement:
  - `INITIATED`: Payment session started.
  - `SUCCESSFUL`: Funds captured and validated via webhook.
  - `FAILED`: Payment declined by card network or gateway.
  - `REFUNDED`: Monies reversed back to patient following approved cancellation.
- **Payment Receipt / Invoice:** An immutable electronic statement documenting the transaction ID, date, consultation ID, breakdown of fees, platform commission, and tax.

---

## 5. Domain-Driven Design (DDD) Technical Mapping

To guarantee seamless alignment between domain terminology and codebase architecture, developers must adhere to the following taxonomy:

| Domain Concept | DDD Pattern | Recommended Class / Interface Name | Database Entity / Collection |
| :--- | :--- | :--- | :--- |
| **Patient Profile** | Aggregate Root / Entity | `Patient`, `PatientProfile` | `patients` / `patient_profiles` |
| **Doctor Profile** | Aggregate Root / Entity | `Doctor`, `DoctorProfile` | `doctors` / `doctor_profiles` |
| **Symptom** | Value Object / Entity | `Symptom`, `SymptomCode` | `symptoms` |
| **Prediction Request** | Value Object | `PredictionRequest` | `prediction_requests` |
| **Preliminary Assessment**| Aggregate Root | `HealthAssessment`, `PredictionResult`| `health_assessments` |
| **Disease Prediction** | Value Object | `DiseasePrediction`, `PredictedCondition`| Embedded in `health_assessments` |
| **ML Inference Service** | Domain Service | `DiseasePredictionEngine`, `InferenceService` | N/A (Stateless Service) |
| **Appointment / Consultation** | Aggregate Root | `Consultation`, `Appointment` | `consultations` |
| **Time Slot** | Value Object | `AvailabilitySlot`, `TimeSlot` | `doctor_availability` |
| **Chat Message** | Entity | `ChatMessage` | `chat_messages` |
| **Consultation Room** | Aggregate / Context | `ConsultationSession`, `ChatRoom` | `consultation_rooms` |
| **Transaction** | Aggregate Root | `PaymentTransaction` | `transactions` / `payments` |

---

## 6. Prohibited Terms & Prescribed Replacements

To eliminate ambiguity and prevent medical or legal liability, strictly observe the following terminology rules across all code, tests, UI copy, and documentation:

| Prohibited Expression | Mandatory Prescribed Term | Rationale |
| :--- | :--- | :--- |
| ❌ *Medical Diagnosis* | ✅ **Disease Prediction / Preliminary Health Assessment** | SymptoScan is an AI-powered screening tool, not a certified clinical diagnostic device. Using the word "Diagnosis" incurs medical malpractice risk. |
| ❌ *Cure / Prescribed Medication* | ✅ **Recommended Precautions / Lifestyle Guidance** | The platform does not prescribe restricted pharmaceutical regimens autonomously. |
| ❌ *Customer / User (in clinical context)* | ✅ **Patient** | Accurately models the healthcare domain relationship. |
| ❌ *Doctor Meeting / Video Call* | ✅ **Consultation** | Retains standard medical terminology. |
| ❌ *Price / Tag* | ✅ **Consultation Fee** | Reflects professional medical tariff structure. |
| ❌ *Buggy / Inaccurate Model* | ✅ **Confidence Threshold Variance** | Maintains precise statistical and analytical framing in ML telemetry. |

---

## 7. Document Lifecycle & Maintenance

1. **Authority:** This document serves as the canonical linguistic specification for the SymptoScan ecosystem.
2. **Change Management:** Any addition, modification, or deprecation of domain terms must undergo a Pull Request (PR) with approval from the Lead Architect and Medical Domain Advisor.
3. **Submission Reference:** Use the GitHub raw or permanent tree link for this file when updating project submission forms:
   - Repository Target: `https://github.com/<your-username-or-org>/SymptoScan/blob/main/UBIQUITOUS_LANGUAGE.md`
