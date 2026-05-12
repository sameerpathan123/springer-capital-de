import pandas as pd
import os

# ============================================================
# SPRINGER CAPITAL - DATA ENGINEERING ASSESSMENT
# Author: Sameer Ahammad Khan Patan
# ============================================================

print("=" * 60)
print("SPRINGER CAPITAL - DATA ENGINEERING PIPELINE")
print("=" * 60)

# ============================================================
# STEP 1: LOAD ALL CSV FILES
# ============================================================
print("\n[1] Loading CSV files...")

base_path = os.path.dirname(os.path.abspath(__file__))

lead_log = pd.read_csv(os.path.join(base_path, 'lead_log.csv'))
paid_transactions = pd.read_csv(os.path.join(base_path, 'paid_transactions.csv'))
referral_rewards = pd.read_csv(os.path.join(base_path, 'referral_rewards.csv'))
user_logs = pd.read_csv(os.path.join(base_path, 'user_logs.csv'))
user_referral_logs = pd.read_csv(os.path.join(base_path, 'user_referral_logs.csv'))
user_referral_statuses = pd.read_csv(os.path.join(base_path, 'user_referral_statuses.csv'))
user_referrals = pd.read_csv(os.path.join(base_path, 'user_referrals.csv'))

print("All CSV files loaded!")

# ============================================================
# STEP 2: DATA PROFILING
# ============================================================
print("\n[2] Data Profiling...")

dfs = {
    'lead_log': lead_log,
    'paid_transactions': paid_transactions,
    'referral_rewards': referral_rewards,
    'user_logs': user_logs,
    'user_referral_logs': user_referral_logs,
    'user_referral_statuses': user_referral_statuses,
    'user_referrals': user_referrals
}

profiling_results = []
for name, df in dfs.items():
    for col in df.columns:
        profiling_results.append({
            'table': name,
            'column': col,
            'data_type': str(df[col].dtype),
            'null_count': int(df[col].isnull().sum()),
            'distinct_count': int(df[col].nunique()),
            'total_rows': len(df)
        })

profiling_df = pd.DataFrame(profiling_results)
profiling_df.to_csv('data_profiling_report.csv', index=False)
print("Profiling complete! Saved to data_profiling_report.csv")

# ============================================================
# STEP 3: DATA CLEANING
# ============================================================
print("\n[3] Cleaning data...")

# Convert datetime columns
user_referrals['referral_at'] = pd.to_datetime(user_referrals['referral_at'], utc=True, errors='coerce')
paid_transactions['transaction_at'] = pd.to_datetime(paid_transactions['transaction_at'], utc=True, errors='coerce')
user_logs['membership_expired_date'] = pd.to_datetime(user_logs['membership_expired_date'], utc=True, errors='coerce')
referral_rewards['created_at'] = pd.to_datetime(referral_rewards['created_at'], utc=True, errors='coerce')

print("Data cleaning complete!")

# ============================================================
# STEP 4: JOIN TABLES
# ============================================================
print("\n[4] Joining tables...")

# Start with user_referrals as base
df = user_referrals.copy()

# Merge referral status
df = df.merge(
    user_referral_statuses[['id', 'description']].rename(
        columns={'id': 'user_referral_status_id', 'description': 'referral_status'}),
    on='user_referral_status_id', how='left'
)

# Merge referral rewards
df = df.merge(
    referral_rewards[['id', 'reward_value', 'created_at', 'reward_type']].rename(
        columns={'id': 'referral_reward_id', 'created_at': 'reward_granted_at'}),
    on='referral_reward_id', how='left'
)

# Merge paid transactions
df = df.merge(
    paid_transactions[['transaction_id', 'transaction_status',
                       'transaction_at', 'transaction_location', 'transaction_type']],
    on='transaction_id', how='left'
)

# Merge user_logs for referrer info
df = df.merge(
    user_logs[['user_id', 'name', 'homeclub', 'membership_expired_date', 'is_deleted']].rename(
        columns={
            'user_id': 'referrer_id',
            'name': 'referrer_name_full',
            'homeclub': 'referrer_homeclub',
            'membership_expired_date': 'referrer_membership_expired',
            'is_deleted': 'referrer_is_deleted'
        }),
    on='referrer_id', how='left'
)

# Merge user_referral_logs
url_logs = user_referral_logs[['user_referral_id', 'is_reward_granted']].rename(
    columns={'user_referral_id': 'referral_id'})
url_logs = url_logs.drop_duplicates(subset=['referral_id'])
df = df.merge(url_logs, on='referral_id', how='left')

# Source category mapping
def get_source_category(source):
    if pd.isna(source):
        return None
    if source == 'User Sign Up':
        return 'Online'
    elif source == 'Draft Transaction':
        return 'Offline'
    elif source == 'Lead':
        return 'Lead'
    return source

df['referral_source_category'] = df['referral_source'].apply(get_source_category)

print(f"Tables joined! Records: {len(df)}")

# ============================================================
# STEP 5: BUSINESS LOGIC - FRAUD DETECTION
# ============================================================
print("\n[5] Applying business logic...")

now = pd.Timestamp.now(tz='UTC')

def is_valid_referral(row):
    try:
        reward_value = row.get('reward_value', None)
        referral_status = str(row.get('referral_status', '')).strip()
        transaction_id = row.get('transaction_id', None)
        transaction_status = str(row.get('transaction_status', '')).strip().upper()
        transaction_type = str(row.get('transaction_type', '')).strip().upper()
        referral_at = row.get('referral_at', None)
        transaction_at = row.get('transaction_at', None)
        membership_expired = row.get('referrer_membership_expired', None)
        is_deleted = row.get('referrer_is_deleted', False)
        is_reward_granted = row.get('is_reward_granted', False)
        has_reward = pd.notna(reward_value) and float(reward_value) > 0
        has_transaction = pd.notna(transaction_id) and str(transaction_id).strip() != ''

        # VALID Condition 1: Full valid referral
        if (has_reward
                and referral_status == 'Berhasil'
                and has_transaction
                and transaction_status == 'PAID'
                and transaction_type == 'NEW'
                and pd.notna(transaction_at)
                and pd.notna(referral_at)
                and transaction_at > referral_at
                and transaction_at.month == referral_at.month
                and transaction_at.year == referral_at.year
                and (pd.isna(membership_expired) or membership_expired > now)
                and not is_deleted
                and is_reward_granted):
            return True

        # VALID Condition 2: Pending or failed with no reward
        if referral_status in ['Menunggu', 'Tidak Berhasil'] and not has_reward:
            return True

        return False

    except Exception:
        return False

df['is_business_logic_valid'] = df.apply(is_valid_referral, axis=1)

# ============================================================
# STEP 6: DEDUPLICATE AND GENERATE OUTPUT
# ============================================================
print("\n[6] Generating output report...")

output_cols = [
    'referral_id', 'referral_source', 'referral_source_category',
    'referral_at', 'referrer_id', 'referrer_name',
    'referee_id', 'referee_name', 'referee_phone',
    'referral_status', 'reward_value', 'reward_granted_at',
    'transaction_id', 'transaction_status', 'transaction_at',
    'transaction_location', 'transaction_type',
    'updated_at', 'is_reward_granted', 'is_business_logic_valid'
]

# Keep only columns that exist
output_cols = [c for c in output_cols if c in df.columns]
output_df = df[output_cols].copy()

# Deduplicate by referral_id
output_df = output_df.drop_duplicates(subset=['referral_id'], keep='first')
output_df = output_df.reset_index(drop=True)

output_df.to_csv('referral_report.csv', index=False)

print(f"\n{'='*60}")
print("PIPELINE COMPLETE!")
print(f"{'='*60}")
print(f"Total records: {len(output_df)}")
print(f"Valid referrals: {output_df['is_business_logic_valid'].sum()}")
print(f"Invalid referrals: {(~output_df['is_business_logic_valid']).sum()}")
print(f"\nOutput saved to: referral_report.csv")
print(f"Profiling saved to: data_profiling_report.csv")