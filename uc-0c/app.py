"""
UC-0C app.py — Municipal Budget Growth Analysis.
Computes period-over-period growth metrics for a specific ward and category.
Enforces strict operational boundaries per agents.md and skills.md.
"""
import argparse
import pandas as pd
import sys
from typing import Tuple, Optional


def load_dataset(csv_path: str) -> Tuple[pd.DataFrame, dict]:
    """
    Load and validate budget CSV file.
    
    Validates required columns, identifies null actual_spend rows,
    and reports data quality issues.
    
    Args:
        csv_path: Path to the budget CSV file
        
    Returns:
        Tuple of (validated_dataframe, quality_report_dict)
        
    Raises:
        SystemExit: If required columns missing or file cannot be read
    """
    required_columns = {'period', 'ward', 'category', 'budgeted_amount', 'actual_spend', 'notes'}
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"ERROR: File not found: {csv_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Cannot read file: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Validate required columns
    missing_columns = required_columns - set(df.columns)
    if missing_columns:
        print(f"ERROR: Missing required columns: {missing_columns}", file=sys.stderr)
        sys.exit(1)
    
    # Identify null rows
    null_rows = df[df['actual_spend'].isna()]
    quality_report = {
        'total_rows': len(df),
        'null_count': len(null_rows),
        'null_details': null_rows[['period', 'ward', 'category', 'notes']].to_dict('records') if len(null_rows) > 0 else []
    }
    
    return df, quality_report


def compute_growth(
    df: pd.DataFrame,
    ward: str,
    category: str,
    growth_type: str
) -> pd.DataFrame:
    """
    Compute period-over-period growth for a specific ward and category.
    
    Enforces operational boundaries:
    - Never imputes missing actual_spend values
    - Flags rows where actual_spend is null
    - Skips growth computation if previous period value is null or zero
    - Includes formula in output
    
    Args:
        df: Validated dataset
        ward: Ward name
        category: Category name
        growth_type: Growth type (MoM, YoY, etc.)
        
    Returns:
        DataFrame with growth metrics
        
    Raises:
        SystemExit: If parameters missing, ward/category not found, or growth_type invalid
    """
    if not growth_type:
        print("ERROR: --growth-type must be specified (e.g., MoM, YoY)", file=sys.stderr)
        sys.exit(1)
    
    if growth_type not in ['MoM', 'YoY']:
        print(f"ERROR: Unsupported growth_type: {growth_type}. Supported: MoM, YoY", file=sys.stderr)
        sys.exit(1)
    
    # Filter for ward and category
    filtered = df[(df['ward'] == ward) & (df['category'] == category)].copy()
    
    if len(filtered) == 0:
        print(f"ERROR: No data found for Ward='{ward}' and Category='{category}'", file=sys.stderr)
        sys.exit(1)
    
    # Sort by period to ensure chronological order
    filtered = filtered.sort_values('period').reset_index(drop=True)
    
    # Determine period offset based on growth_type
    period_offset = 1 if growth_type == 'MoM' else 12
    
    # Compute growth
    filtered['previous_period'] = None
    filtered['previous_actual_spend'] = None
    filtered['growth_value'] = None
    filtered['growth_formula'] = None
    filtered['null_flag'] = False
    filtered['null_reason'] = None
    
    for idx in range(len(filtered)):
        current_spend = filtered.loc[idx, 'actual_spend']
        
        # Flag null actual_spend
        if pd.isna(current_spend):
            filtered.loc[idx, 'null_flag'] = True
            filtered.loc[idx, 'null_reason'] = filtered.loc[idx, 'notes']
            filtered.loc[idx, 'growth_formula'] = 'N/A (null actual_spend)'
            continue
        
        # Look for previous period
        prev_idx = idx - period_offset if growth_type == 'MoM' else idx - 1
        
        if prev_idx < 0:
            # No previous period available
            filtered.loc[idx, 'growth_formula'] = 'N/A (no previous period)'
            continue
        
        # For MoM, check if we actually have a prior month
        if growth_type == 'MoM' and prev_idx < 0:
            filtered.loc[idx, 'growth_formula'] = 'N/A (no previous period)'
            continue
        
        previous_spend = filtered.loc[prev_idx, 'actual_spend']
        
        # Check if previous spend is null or zero
        if pd.isna(previous_spend) or previous_spend == 0:
            filtered.loc[idx, 'growth_formula'] = 'N/A (previous period null or zero)'
            continue
        
        # Compute growth: (current - previous) / previous * 100
        growth = ((current_spend - previous_spend) / previous_spend) * 100
        filtered.loc[idx, 'previous_actual_spend'] = previous_spend
        filtered.loc[idx, 'growth_value'] = round(growth, 1)
        filtered.loc[idx, 'growth_formula'] = f'((${current_spend}L - ${previous_spend}L) / ${previous_spend}L) * 100'
    
    # Select output columns
    output_cols = [
        'period', 'ward', 'category', 'budgeted_amount', 'actual_spend',
        'previous_actual_spend', 'growth_value', 'growth_formula',
        'null_flag', 'null_reason', 'notes'
    ]
    
    result = filtered[output_cols].copy()
    return result


def main():
    parser = argparse.ArgumentParser(
        description='Municipal Budget Growth Analysis Agent'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to budget CSV file'
    )
    parser.add_argument(
        '--ward',
        required=True,
        help='Ward name for analysis'
    )
    parser.add_argument(
        '--category',
        required=True,
        help='Category name for analysis'
    )
    parser.add_argument(
        '--growth-type',
        required=True,
        help='Growth type: MoM (Month-over-Month) or YoY (Year-over-Year)'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Output CSV file path'
    )
    
    args = parser.parse_args()
    
    # Load and validate dataset
    print(f"Loading dataset from {args.input}...", file=sys.stderr)
    df, quality_report = load_dataset(args.input)
    print(f"Dataset loaded: {quality_report['total_rows']} rows", file=sys.stderr)
    
    if quality_report['null_count'] > 0:
        print(f"WARNING: {quality_report['null_count']} null actual_spend rows detected:", file=sys.stderr)
        for null_row in quality_report['null_details']:
            print(
                f"  - {null_row['period']} | {null_row['ward']} | {null_row['category']} | {null_row['notes']}",
                file=sys.stderr
            )
    
    # Compute growth for specified ward and category
    print(
        f"Computing {args.growth_type} growth for Ward='{args.ward}', Category='{args.category}'...",
        file=sys.stderr
    )
    result = compute_growth(df, args.ward, args.category, args.growth_type)
    
    # Write output
    result.to_csv(args.output, index=False)
    print(f"Output written to {args.output}", file=sys.stderr)
    print(f"Rows processed: {len(result)}", file=sys.stderr)


if __name__ == "__main__":
    main()
