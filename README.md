EcoTrack: Microservices-Based Resource Monitoring

This project demonstrates a transition from Monolithic to Microservices architecture using Flask and SQLite, integrated with Agile Feature Toggling and DevOps (Docker) practices.

Project Structure

user-service/: Handles profiles and the main UI dashboard.

data-service/: API for logging resource metrics (Energy/Water).

monolithic-version/: Single file version for performance benchmarking.

Dockerfile.*: Containerization instructions.

Quick Start

Run docker-compose up --build

Access the User Dashboard at http://localhost:5001

Access the Data API at http://localhost:5002