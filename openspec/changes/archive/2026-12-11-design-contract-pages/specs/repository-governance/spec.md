## ADDED Requirements

### Requirement: The product design contract stays one authority across its pages

The product design contract SHALL remain one authority when pages for a reader task carry parts of
it. Its umbrella page SHALL keep every anchor that the paradigm requires and SHALL name each such
page as the owner of its subject, and the product SHALL read a reader task's sections from the page
that the umbrella names for that task.

#### Scenario: A reader task reads its own contract page

- **WHEN** the product's context reader names the contract for the adoption or the recovery task
- **THEN** it names the page that the umbrella links for that task, and each section it names is a
  heading of that page
- **AND** the umbrella page keeps every anchor that the paradigm requires
