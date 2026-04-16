from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "blood_donor_finder_secret_key_2026"

PENDING_FILE = "pending_donors.txt"
APPROVED_FILE = "approved_donors.txt"


@app.route("/")
def home():
    # Get stats for dashboard
    pending_count = 0
    approved_count = 0

    try:
        with open(PENDING_FILE, "r") as f:
            pending_count = len(f.readlines())
    except FileNotFoundError:
        pass

    try:
        with open(APPROVED_FILE, "r") as f:
            approved_count = len(f.readlines())
    except FileNotFoundError:
        pass

    total_count = pending_count + approved_count
    return render_template(
        "home.html",
        pending_count=pending_count,
        approved_count=approved_count,
        total_count=total_count,
    )


@app.route("/donor", methods=["GET", "POST"])
def donor():
    error = None
    if request.method == "POST":
        try:
            name = request.form["name"].strip()
            blood = request.form["blood"].strip()
            city = request.form["city"].strip()
            phone = request.form["phone"].strip()
            age = int(request.form["age"])
            weight = float(request.form["weight"])

            # Validation
            if age < 18:
                error = "❌ You must be at least 18 years old to donate blood"
            elif weight < 50:
                error = "❌ You must weigh at least 50 kg to donate blood"
            elif not name or not blood or not city or not phone:
                error = "❌ Please fill in all fields"
            else:
                # Store donor data with age and weight
                with open(PENDING_FILE, "a") as f:
                    f.write(f"{name},{blood},{city},{phone},{age},{weight}\n")

                flash(f"✓ New donor registered: {name} ({blood})", "success")
                return redirect(url_for("home"))
        except ValueError:
            error = "❌ Please enter valid numbers for age and weight"

    return render_template("donor.html", error=error)


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        donor_data = request.form["donor"].strip()
        action = request.form.get("action", "approve")

        if action == "approve":
            with open(APPROVED_FILE, "a") as f:
                f.write(donor_data + "\n")
            donor_name = donor_data.split(",")[0]
            flash(f"✅ Donator {donor_name} approved successfully!", "success")
        elif action == "delete":
            donor_name = donor_data.split(",")[0]
            flash(f"❌ Donor {donor_name} deleted successfully!", "error")

        # Remove from pending file
        try:
            with open(PENDING_FILE, "r") as f:
                lines = f.readlines()
            with open(PENDING_FILE, "w") as f:
                for line in lines:
                    if line.strip() != donor_data:
                        f.write(line)
        except FileNotFoundError:
            pass

        return redirect(url_for("admin"))

    try:
        with open(PENDING_FILE, "r") as f:
            pending = f.readlines()
    except FileNotFoundError:
        pending = []

    # Get stats
    approved_count = 0
    try:
        with open(APPROVED_FILE, "r") as f:
            approved_count = len(f.readlines())
    except FileNotFoundError:
        pass

    return render_template("admin.html", pending=pending, approved_count=approved_count)


@app.route("/patient", methods=["GET", "POST"])
def patient():
    donors = []

    if request.method == "POST":
        blood = request.form["blood"].strip()
        city = request.form["city"].strip()
        amount = request.form.get("amount", "").strip()

        try:
            with open(APPROVED_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split(",")
                        if len(parts) >= 4:
                            name, b, c, phone = parts[0], parts[1], parts[2], parts[3]
                            if b.strip() == blood and c.strip() == city:
                                donors.append((name.strip(), phone.strip()))
        except FileNotFoundError:
            pass

    return render_template("patient.html", donors=donors)


if __name__ == "__main__":
    app.run(debug=True)
