# Clio Simulator

This repository provides a lightweight simulator for Clio-like case management
that is intentionally limited to adding matters, contacts, and tasks.

## Requirements

- Python 3.9+

## Usage

The simulator persists data to a JSON file (default: `simulator_data.json`).
Use the CLI to add records and list what you have created.

### Add a contact

```bash
python clio_simulator.py add-contact --name "Ada Lovelace" --email ada@example.com --phone 555-0101
```

### Add a matter

```bash
python clio_simulator.py add-matter --title "IP Review" --description "Patent prep" --contact-id 1
```

### Add a task

```bash
python clio_simulator.py add-task --title "Draft filing" --due-date 2024-12-01 --matter-id 1
```

### List stored records

```bash
python clio_simulator.py list contacts
python clio_simulator.py list matters
python clio_simulator.py list tasks
```

### Alternate data file

If you want to keep multiple simulation datasets, pass a different path:

```bash
python clio_simulator.py --data-file my_data.json add-contact --name "Test User"
```
