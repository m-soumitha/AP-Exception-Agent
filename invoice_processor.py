import pandas as pd


def process_invoices():

    vendors = pd.read_csv("data/vendors.csv")

    purchase_orders = pd.read_csv("data/purchase_orders.csv")

    invoices = pd.read_csv("data/invoices.csv")

    data = invoices.merge(
        purchase_orders,
        on=["po_id", "vendor_id"],
        how="left"
    )

    data = data.merge(
        vendors,
        on="vendor_id",
        how="left"
    )

    results = []

    for _, invoice in data.iterrows():

        invoice_id = invoice["invoice_id"]

        vendor = invoice["vendor_name"]

        invoice_amount = invoice["invoice_amount"]

        po_amount = invoice["po_amount"]

        payment_terms = invoice["payment_terms"]

        fuel_surcharge_allowed = invoice["fuel_surcharge_allowed"]

        max_surcharge_percent = invoice["max_surcharge_percent"]

        if pd.isna(po_amount) or po_amount == 0:

            results.append({
                "invoice_id": invoice_id,
                "vendor": vendor,
                "invoice_amount": invoice_amount,
                "po_amount": po_amount,
                "variance_percent": None,
                "payment_terms": payment_terms,
                "fuel_surcharge_allowed": fuel_surcharge_allowed,
                "max_surcharge_percent": max_surcharge_percent,
                "status": "ESCALATE",
                "reason": "Missing or invalid Purchase Order"
            })

            continue

        difference = invoice_amount - po_amount

        variance_percent = (difference / po_amount) * 100

        if fuel_surcharge_allowed == "Yes":

            if 0 <= variance_percent <= max_surcharge_percent:

                status = "APPROVE"

                reason = "Within vendor surcharge allowance"

            else:

                status = "ESCALATE"

                reason = "Variance exceeds vendor surcharge policy"

        else:

            if difference == 0:

                status = "APPROVE"

                reason = "Invoice matches Purchase Order"

            else:

                status = "ESCALATE"

                reason = "Invoice amount differs from Purchase Order"

        results.append({

            "invoice_id": invoice_id,

            "vendor": vendor,

            "invoice_amount": invoice_amount,

            "po_amount": po_amount,

            "variance_percent": round(variance_percent, 2),

            "payment_terms": payment_terms,

            "fuel_surcharge_allowed": fuel_surcharge_allowed,

            "max_surcharge_percent": max_surcharge_percent,

            "status": status,

            "reason": reason

        })

    return pd.DataFrame(results)


if __name__ == "__main__":

    result = process_invoices()

    print("\n===== AP INVOICE EXCEPTION REPORT =====\n")

    print(result.to_string(index=False))

    result.to_csv(
        "data/exception_report.csv",
        index=False
    )

    print("\nReport saved to data/exception_report.csv")