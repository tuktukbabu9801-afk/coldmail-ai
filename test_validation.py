import csv
with open('clutch_digital_marketing_agencies.csv', 'r') as f:
    reader = csv.reader(f)
    header = next(reader)
    assert header == ["Company Name", "Website", "Public Business Email", "Contact Page URL", "City", "Services", "Clutch Profile URL"]
    rows = list(reader)
    assert len(rows) >= 200, f"Expected at least 200 rows, got {len(rows)}"

    # Check for empty emails or missing clutch profile URL
    for row in rows:
        assert row[2] != "", f"Empty email for {row[0]}"
        assert "clutch.co" in row[6], f"Invalid Clutch URL for {row[0]}: {row[6]}"

print("All checks passed!")
