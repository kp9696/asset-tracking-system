# Asset Tracking System

A lightweight asset inventory and monitoring system built with **Flask + PostgreSQL + Windows PowerShell agent**.

This project tracks:

- Device hardware inventory
- Software inventory
- Device last-seen status
- Device movement/location
- Dashboard monitoring UI
- Map view of devices
- Login-protected dashboard

---

## Architecture

Windows Agent → Flask API → PostgreSQL → Dashboard UI

Agent runs on Windows machines and sends system information to the server.

---

## Features

### Dashboard
- Auto refresh every 30 seconds
- Online / offline status
- Device summary cards
- Clickable device details

### Device Details
- Hardware information
- Installed software
- Last seen time

### Software Inventory
Tracks installed applications per device.

### Map View
Shows device location using:
- GPS (if available)
- Public IP location fallback

### Authentication
Login-protected dashboard.

---

## Tech Stack

- Python Flask
- PostgreSQL
- Bootstrap UI
- PowerShell Windows Agent
- Nginx (optional)
- GitHub

---

## Project Structure
