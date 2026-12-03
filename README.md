# FrameFlow AI 🚀
### Your AI-Powered Photography Studio Management System

FrameFlow AI is an intelligent, multi-agent photography studio management platform designed to automate and simplify everyday studio operations. It uses specialized AI agents to handle customer enquiries, generate quotations, manage bookings, coordinate photography workflows, support marketing, and track financial activities.

The platform combines AI-powered decision-making with automated business workflows, helping photography studio owners manage their businesses efficiently from a single dashboard.

---

## 🎯 Problem Statement

Photography studios handle multiple activities every day, including customer communication, quotation preparation, appointment scheduling, payment tracking, event coordination, and marketing.

Managing these activities manually can lead to:
- Delayed responses to customer enquiries.
- Errors in quotation calculations.
- Double bookings and scheduling conflicts.
- Missed payment follow-ups.
- Poor coordination between studio operations.
- Time-consuming administrative work.

**FrameFlow AI solves these challenges through a coordinated team of specialized AI agents and a centralized management platform.**

## 💡 Our Solution

FrameFlow AI introduces an AI-powered virtual workforce in which each agent is responsible for a specific business function.

A central Supervisor Agent coordinates the other agents, delegates tasks, monitors execution, and requests human approval whenever an important business action requires authorization.

The system is designed to reduce repetitive work while keeping the studio owner in control.

## 🤖 AI Agents

| Agent | Responsibilities |
|---|---|
| Supervisor Agent | Coordinates agents and manages workflows |
| Customer Agent | Handles customer enquiries and communication |
| Quotation Agent | Generates photography packages and quotations |
| Booking Agent | Checks availability and manages appointments |
| Marketing Agent | Helps create promotional content and campaigns |
| Finance Agent | Tracks invoices, payments, and outstanding balances |
| Production Agent | Coordinates shoots, editing, and delivery workflows |

All agents can share the same configured LLM provider while maintaining separate instructions, responsibilities, and tools.

## ✨ Key Features

- **AI Customer Management:** Organizes customer details and enquiries.
- **Smart Quotation Generation:** Calculates quotations based on selected packages and services.
- **Appointment Scheduling:** Checks available slots and prevents conflicting bookings.
- **Human Approval Workflow:** Sends important actions for owner approval.
- **Telegram Integration:** Provides notifications and approval interactions through a Telegram bot.
- **Financial Tracking:** Maintains invoice and payment status.
- **Production Management:** Tracks photography assignments and delivery progress.
- **AI Marketing Assistance:** Generates promotional ideas and marketing content.
- **Centralized Dashboard:** Displays business activities and operational summaries.
- **Execution Logs:** Records workflow activity and agent actions.

## 🏗️ System Architecture

```text
                 CUSTOMER / STUDIO OWNER
                          |
                          v
                  FRAMEFLOW AI DASHBOARD
                          |
                          v
                   FASTAPI BACKEND
                          |
                          v
                    SUPERVISOR AGENT
                          |
          +---------------+---------------+
          |               |               |
          v               v               v
     CUSTOMER         QUOTATION         BOOKING
      AGENT             AGENT            AGENT
          |               |               |
          +---------------+---------------+
                          |
             +------------+------------+
             |            |            |
             v            v            v
          FINANCE       MARKETING    PRODUCTION
           AGENT         AGENT         AGENT
             |            |            |
             +------------+------------+
                          |
                          v
                OWNER APPROVAL WORKFLOW
                          |
               +----------+----------+
               |                     |
               v                     v
          TELEGRAM BOT          DATABASE
               |
               v
          APPROVED
