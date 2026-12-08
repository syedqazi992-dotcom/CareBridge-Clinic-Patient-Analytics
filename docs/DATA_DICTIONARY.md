# Data dictionary

## Patient

`id` is a synthetic CareBridge identifier; `name`, `dob`, `phone`, and `email` are demonstration contact fields; `referral_source` and `referral_status` describe administration; `active` supports soft deactivation.

## Appointment

`patient_id` links to a synthetic patient; `date`, `time`, `type`, and `status` describe scheduling; reminder and attendance-history fields feed the operational no-show model; `notes` is administrative only.

## Referral

`source`, `date`, `status`, `department`, and `follow_up` track an administrative referral pathway. No clinical triage or NHS identifier is stored.

## Audit event

Stores the operation type, entity, entity ID, JSON detail summary and UTC timestamp. Production use requires access controls, retention rules and tamper-evident centralized logging.
