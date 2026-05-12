# Data Dictionary - Springer Capital Referral Report
**Author:** Sameer Ahammad Khan Patan
**Purpose:** This document explains each column in the final referral_report.csv for business users.

---

## Output Report Columns (referral_report.csv)

| Column Name | Data Type | Description | Example Value |
|-------------|-----------|-------------|---------------|
| referral_id | STRING | Unique identifier for each referral | "9331c8f144dad5a3b8e4a10467b4343a" |
| referral_source | STRING | How the referral was made | "User Sign Up", "Draft Transaction", "Lead" |
| referral_source_category | STRING | Category of referral source | "Online", "Offline", "Lead" |
| referral_at | DATETIME | When the referral was created | "2023-06-15 14:35:00" |
| referrer_id | STRING | ID of the user who made the referral | "2c71c5d66c7e12a0b3c200ba6ed3b78e" |
| referrer_name | STRING | Name of the user who made the referral | "John Doe" |
| referee_id | STRING | ID of the new user being referred | "f12348hbsdkjkfhkjdf" |
| referee_name | STRING | Name of the new user being referred | "Jhon Doe" |
| referee_phone | STRING | Phone number of the new user | "987-654-3210" |
| referral_status | STRING | Current status of the referral | "Berhasil", "Menunggu", "Tidak Berhasil" |
| reward_value | INTEGER | Value of reward given to referrer | 30 |
| reward_granted_at | DATETIME | When the reward was granted | "2023-06-30 14:00:00" |
| transaction_id | STRING | ID of the payment transaction linked to referral | "1d1eb8a9e864a1cccb2d8503 98461807" |
| transaction_status | STRING | Status of the payment transaction | "Paid" |
| transaction_at | DATETIME | When the transaction occurred | "2023-06-20 10:00:00" |
| transaction_location | STRING | Location where transaction happened | "BENHIL" |
| transaction_type | STRING | Type of transaction | "New" |
| updated_at | DATETIME | When the referral record was last updated | "2023-06-21 12:00:00" |
| is_reward_granted | BOOLEAN | Whether reward has been granted | TRUE / FALSE |
| is_business_logic_valid | BOOLEAN | Whether referral reward is valid or fraudulent | TRUE / FALSE |

---

## Referral Status Definitions

| Status | Meaning |
|--------|---------|
| Berhasil | Successful - referral completed successfully |
| Menunggu | Pending - referral is still being processed |
| Tidak Berhasil | Failed - referral was not successful |

---

## Business Logic Validation Rules

### Valid Referral (is_business_logic_valid = TRUE):
- Reward value is greater than 0
- Referral status is "Berhasil" (Successful)
- Has a valid transaction ID
- Transaction status is "PAID"
- Transaction type is "NEW"
- Transaction occurred AFTER the referral was created
- Transaction happened in the SAME month as referral
- Referrer membership has NOT expired
- Referrer account is NOT deleted
- Reward has been granted

### Also Valid:
- Referral status is "Menunggu" or "Tidak Berhasil" AND no reward assigned

### Invalid Referral (is_business_logic_valid = FALSE):
- Reward > 0 but status is not "Berhasil"
- Reward > 0 but no transaction ID exists
- No reward but has a transaction ID
- Transaction occurred BEFORE the referral was created

---

## Input Tables Summary

| Table | Rows | Description |
|-------|------|-------------|
| user_referrals | 46 | Main referral records |
| user_referral_logs | - | Referral activity logs |
| user_logs | - | User account information |
| user_referral_statuses | 3 | Status lookup table |
| referral_rewards | - | Reward details |
| paid_transactions | - | Payment transaction records |
| lead_log | - | Lead information |