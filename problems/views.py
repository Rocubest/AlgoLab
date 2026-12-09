from django.shortcuts import get_object_or_404, redirect, render
from .models import Problem, Submission
from .services import COMPILER_LANGUAGES, evaluate_problem_on_judge0
from django.http import JsonResponse


def problem_list(request):
    topic = request.GET.get("topic", "").strip()
    difficulty = request.GET.get("difficulty", "").strip()
    status_filter = request.GET.get("status", "").strip()
    search = request.GET.get("q", "").strip()

    problems = Problem.objects.all()
    if topic:
        problems = problems.filter(topic=topic)
    if difficulty:
        problems = problems.filter(difficulty=difficulty)

    solved_ids = set()
    if request.user.is_authenticated:
        solved_ids = set(
            Submission.objects.filter(user=request.user, verdict="AC")
            .values_list("problem_id", flat=True)
        )

    all_problems = list(problems)

    if status_filter == "solved":
        all_problems = [p for p in all_problems if p.id in solved_ids]
    elif status_filter == "unsolved":
        all_problems = [p for p in all_problems if p.id not in solved_ids]

    if search:
        q = search.lower().replace("ё", "е")
        all_problems = [
            p for p in all_problems
            if q in (p.title or "").lower().replace("ё", "е")
            or q in (p.statement or "").lower().replace("ё", "е")
            or q in (p.get_topic_display() or "").lower().replace("ё", "е")
        ]

    return render(request, "problems/problem_list.html", {
        "problems": all_problems,
        "solved_ids": solved_ids,
        "topics": Problem.TOPIC_CHOICES,
        "difficulties": Problem.DIFFICULTY_CHOICES,
        "selected_topic": topic,
        "selected_difficulty": difficulty,
        "selected_status": status_filter,
        "search_query": search,
    })


def problem_detail(request, slug):
    problem = get_object_or_404(Problem, slug=slug)
    samples = problem.test_cases.filter(is_sample=True)

    if request.user.is_authenticated:
        submissions_qs = problem.submissions.filter(user=request.user).select_related("user")
    else:
        submissions_qs = Submission.objects.none()

    last_submission = submissions_qs.first()
    load_id = request.GET.get("load")
    loaded_submission = None
    if request.user.is_authenticated and load_id and load_id.isdigit():
        loaded_submission = submissions_qs.filter(id=int(load_id)).first()

    if request.method == "POST":
        selected_lang = request.POST.get("language", "python")
        if selected_lang not in COMPILER_LANGUAGES:
            selected_lang = "python"
        source_code = request.POST.get("code", "")
    else:
        target_sub = loaded_submission or last_submission
        default_lang = target_sub.language_key if target_sub else "python"
        selected_lang = default_lang if default_lang in COMPILER_LANGUAGES else "python"
        source_code = target_sub.source_code if target_sub else ""

    error_message = ""

    if request.method == "POST":
        if not source_code.strip():
            error_message = "Код не может быть пустым."
        else:
            result = evaluate_problem_on_judge0(
                problem,
                source_code,
                COMPILER_LANGUAGES[selected_lang]["id"],
            )
            Submission.objects.create(
                user=request.user if request.user.is_authenticated else None,
                problem=problem,
                language_key=selected_lang,
                source_code=source_code,
                verdict=result["verdict"],
                passed_tests=result["passed"],
                total_tests=result["total"],
                exec_time=result.get("time", ""),
                memory_kb=result.get("memory"),
                details=result["details"],
            )
            return redirect("problems:detail", slug=problem.slug)

    submissions = submissions_qs[:15]
    is_solved = submissions_qs.filter(verdict="AC").exists() if request.user.is_authenticated else False

    return render(request, "problems/problem_detail.html", {
        "problem": problem,
        "samples": samples,
        "languages": COMPILER_LANGUAGES,
        "selected_lang": selected_lang,
        "source_code": source_code,
        "submissions": submissions,
        "error_message": error_message,
        "is_solved": is_solved,
    })

def random_wheel_data(request):
    topic = request.GET.get("topic", "").strip()
    difficulty = request.GET.get("difficulty", "").strip()
    status_filter = request.GET.get("status", "").strip()

    qs = Problem.objects.all()
    if topic:
        qs = qs.filter(topic=topic)
    if difficulty:
        qs = qs.filter(difficulty=difficulty)

    solved_ids = set()
    if request.user.is_authenticated:
        solved_ids = set(
            Submission.objects.filter(user=request.user, verdict="AC")
            .values_list("problem_id", flat=True)
        )

    items = list(qs)
    if status_filter == "solved":
        items = [p for p in items if p.id in solved_ids]
    elif status_filter == "unsolved":
        items = [p for p in items if p.id not in solved_ids]

    # Если задач много, берём до 12 штук для читаемости секторов колеса
    # (если меньше — берём все доступные)
    import random
    if len(items) > 12:
        items = random.sample(items, 12)

    data = [
        {
            "id": p.id,
            "slug": p.slug,
            "title": p.title,
            "topic": p.get_topic_display(),
            "difficulty": p.get_difficulty_display(),
            "solved": p.id in solved_ids,
            "url": f"/problems/{p.slug}/",
        }
        for p in items
    ]
    return JsonResponse({"problems": data})