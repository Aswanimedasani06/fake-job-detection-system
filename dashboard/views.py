from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from django.core.paginator import Paginator

from prediction.models import PredictionHistory
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.contrib.auth.decorators import login_required, user_passes_test
import os
import json
import joblib
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "prediction",
    "fake_job_model.pkl"
)

model = joblib.load(MODEL_PATH)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

def home(request):
    return render(request, "dashboard/home.html")


# --------------------------------------------------
# REGISTER
# --------------------------------------------------

def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "dashboard/register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, "dashboard/register.html")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            "Registration successful. Please login."
        )

        return redirect("login")

    return render(request, "dashboard/register.html")
def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("home")

        messages.error(request, "Invalid username or password.")

    return render(request, "dashboard/login.html")
def user_logout(request):
    logout(request)
    return redirect("login")
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")

    return render(request, "dashboard/login.html")
@login_required
@login_required
@login_required
@login_required
def dashboard(request):
    total_predictions = PredictionHistory.objects.count()

    return render(
        request,
        "dashboard/dashboard.html",
        {"total_predictions": total_predictions}
    )
@login_required
@login_required
def history(request):
    search_query = request.GET.get("search", "").strip()
    result_filter = request.GET.get("result", "").strip()

    predictions = PredictionHistory.objects.all().order_by("-created_at")

    if search_query:
        predictions = predictions.filter(
            job_title__icontains=search_query
        )

    if result_filter:
        predictions = predictions.filter(
            prediction__iexact=result_filter
        )

    paginator = Paginator(predictions, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "dashboard/history.html",
        {
            "predictions": page_obj,
            "search_query": search_query,
            "result_filter": result_filter,
        }
    )
def delete_prediction(request, prediction_id):
    prediction = PredictionHistory.objects.get(id=prediction_id)
    prediction.delete()
    return redirect("history")
@login_required(login_url="login")
def prediction_detail(request, prediction_id):

    prediction = PredictionHistory.objects.get(
        id=prediction_id
    )

    return render(
        request,
        "dashboard/prediction_detail.html",
        {
            "prediction": prediction
        }
    )
def logout_view(request):
    logout(request)
    return redirect("login")
def predict_job(request):
    if request.method == "POST":

        title = request.POST.get("title", "")
        company_profile = request.POST.get("company_profile", "")
        description = request.POST.get("description", "")
        requirements = request.POST.get("requirements", "")
        benefits = request.POST.get("benefits", "")

        job_text = " ".join([
            title,
            company_profile,
            description,
            requirements,
            benefits
        ])

        if job_text.strip():

            prediction = model.predict([job_text])[0]

            if prediction == 1:
                result = "FAKE JOB POSTING"
            else:
                result = "REAL JOB POSTING"

            return render(request, "dashboard/dashboard.html", {
                "result": result
            })

    return render(request, "dashboard/dashboard.html")


def analytics(request):
    predictions = PredictionHistory.objects.all()

    total = predictions.count()

    fake_count = predictions.filter(
        prediction__icontains="fake"
    ).count()

    genuine_count = predictions.filter(
        prediction__icontains="genuine"
    ).count()

    unclassified_count = total - fake_count - genuine_count

    fake_percentage = 0

    if total > 0:
        fake_percentage = round(
            (fake_count / total) * 100,
            2
        )

    # Read ML evaluation metrics
    metrics_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "prediction",
        "metrics.json"
    )

    metrics = {
        "accuracy": 0,
        "precision": 0,
        "recall": 0,
        "f1_score": 0
    }

    if os.path.exists(metrics_path):
        with open(metrics_path, "r") as file:
            metrics = json.load(file)

    return render(
        request,
        "dashboard/analytics.html",
        {
            "total": total,
            "fake_count": fake_count,
            "genuine_count": genuine_count,
            "unclassified_count": unclassified_count,
            "fake_percentage": fake_percentage,
            "accuracy": metrics["accuracy"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1_score": metrics["f1_score"],
        }
    )


@login_required

@login_required
def predict(request):

    if request.method == "POST":

        # Get form data
        title = request.POST.get("job_title", "").strip()
        company = request.POST.get("company", "").strip()
        description = request.POST.get("job_description", "").strip()
        requirements = request.POST.get("requirements", "").strip()
        benefits = request.POST.get("benefits", "").strip()

        # Combine job information
        job_text = " ".join([
            title,
            company,
            description,
            requirements,
            benefits
        ])

        if not job_text.strip():
            messages.error(request, "Please enter job details.")
            return render(request, "dashboard/predict.html")

        # Get ML prediction
        result = model.predict([job_text])[0]

        # Convert model output into readable label
        if str(result) == "0":
            prediction = "GENUINE JOB POSTING"
        elif str(result) == "1":
            prediction = "FAKE JOB POSTING"
        else:
            messages.error(
                request,
                "The model returned an unexpected result. Please try again."
            )
            return render(request, "dashboard/predict.html")

        # Calculate confidence
        confidence = 0

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba([job_text])[0]
            confidence = round(max(probabilities) * 100, 2)

        # Save prediction history
        PredictionHistory.objects.create(
            user=request.user,
            job_title=title,
            company_name=company,
            job_description=description,
            requirements=requirements,
            benefits=benefits,
            prediction=prediction,
        )

        # Display result
        return render(
            request,
            "dashboard/predict.html",
            {
                "prediction": prediction,
                "confidence": confidence
            }
        )

    return render(request, "dashboard/predict.html")

@user_passes_test(lambda user: user.is_staff)
@login_required
def admin_dashboard(request):

    total_predictions = PredictionHistory.objects.count()

    fake_jobs = PredictionHistory.objects.filter(
        prediction__icontains="fake"
    ).count()

    genuine_jobs = PredictionHistory.objects.filter(
        prediction__icontains="genuine"
    ).count()

    recent_predictions = PredictionHistory.objects.order_by(
        "-created_at"
    )[:10]

    context = {
        "total_predictions": total_predictions,
        "fake_jobs": fake_jobs,
        "genuine_jobs": genuine_jobs,
        "recent_predictions": recent_predictions,
    }

    return render(
        request,
        "dashboard/admin_dashboard.html",
        context
    )
@login_required
def my_predictions(request):
    predictions = PredictionHistory.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "dashboard/my_predictions.html",
        {"predictions": predictions}
    )




