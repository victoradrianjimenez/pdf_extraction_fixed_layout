# PDF Data Extraction with Fixed Layout (Python + PDFQuery)

A practical example of how to extract structured data from PDF documents using **Python** and **PDFQuery**, leveraging fixed layouts and coordinate-based extraction.

---

## Overview

Extracting data from PDFs can be challenging because they are designed for **visual representation**, not structured data processing.

This project demonstrates a simple and effective approach when working with documents that have a **consistent layout** (such as invoices or reports):

**Use coordinates to locate and extract data directly from the document.**

---

## Key Idea

Instead of trying to interpret the entire document structure:

- Identify where each field is located
- Define bounding boxes (coordinates)
- Extract text within those regions

This approach is:
- Simple
- Fast
- Reliable (when layout is stable)

---

