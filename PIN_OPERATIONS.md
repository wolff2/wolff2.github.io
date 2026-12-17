# Lumivexa Pin calendar

The daily workflow still starts at 05:17 UTC. A scheduled run may start later. Check its summary for the remaining product links and gaps. Warnings appear in Actions, with no external notifications. The Monday Etsy check reports HTTP status and unexpected redirects. A response alone cannot confirm that a listing is available for purchase.

The main XML includes all four boards. Check Pinterest for duplicate imports if both the main feed and individual boards are connected. A feed entry does not prove publication on Pinterest.

For a new product, add its /shop/ page with the pin-source.js script before the closing body tag and add its listing URL to PRODUCTS in scripts/build_guides.py. New unmatched pages are flagged. Store JPEG files in pins/. Prepare a JSON array with the same fields as the existing product records in data/pins.json. Use a new unique numeric suffix on each guid and the matching ?pin= number in each local product link. Use an existing feed name. Run the following in a clean local branch, replacing the date with the earliest desired publication day.

    python3 scripts/plan_pins.py prepared.json 2027-03-17
    python3 scripts/test_pin_queue.py
    python3 scripts/build_guides.py
    python3 scripts/build_feed.py

Review the calendar before committing. Commit only source changes, Pin records and new images. The workflow owns generated outputs and first publication timestamps. Avoid committing local simulation results. Keep old guid and date values intact. Browser visits to product pages with a numeric pin parameter carry utm_content=pin_NUMBER to Etsy listing links. No cookies are set. Guide links retain their original referral campaigns.
