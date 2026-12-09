from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg, Count
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Game, Favorite, Comment, CommentLike, Rating
from .forms import LoginForm, RegisterForm, ProfileEditForm, CommentForm
import base64
import requests
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from problems.models import Problem, Submission

@login_required
def add_comment(request, pk):
    game = get_object_or_404(Game, pk=pk)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid:
            comment = form.save(commit = False)
            comment.game = game
            comment.user = request.user
            comment.save()
            messages.success(request, "Коментарий добавлен!")
            return redirect("game_detail", pk=pk)
    return redirect("game_detail", pk=pk)

@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    game_pk = comment.game.pk

    if comment.user != request.user:
        messages.error(request, "Вы можете удалять только свои комментарии!")
        return redirect("game_detail", pk = game_pk)
    
    comment.delete()
    messages.success(request, "Комментарий удалён!")
    return redirect("game_detail", pk=game_pk)

@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    game_pk = comment.game.pk

    if comment.user != request.user:
        messages.error(request, "Вы можете редактировать только свои комментарии!")
        return redirect("game_detail", pk = game_pk)
    
    if request.method == "POST":
        form = CommentForm(request.POST, instance = comment)
        if form.is_valid():
            form.save()
            messages.success(request, "Комментарий обновлён!")
            return redirect("game_detail", pk=game_pk)
    else:
        form = CommentForm(instance=comment)

    context = {
        'form': form,
        'comment': comment
    }
    
    return render(request, 'games/edit_comment.html', context)

@login_required
def favorite_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related("game")
    favorite_games = [favorite.game for favorite in favorites]

    context = {
        'games': favorite_games,
        'is_favorite_page': True
    }

    return render(request, 'games/favorites.html', context)

@login_required
def add_to_favorites(request, pk):
    game = get_object_or_404(Game, pk=pk)

    _, created = Favorite.objects.get_or_create(user=request.user, game=game)

    if created:
        messages.success(request, f"Игра {game.title} добавлена в избранное!")
    else:
        messages.info(request, f"Игра {game.title} уже в избранном!")
    
    return redirect('game_detail', pk=pk)

@login_required
def remove_from_favorites(request, pk):
    game = get_object_or_404(Game, pk=pk)

    try:
        favorite = Favorite.objects.get(user = request.user, game=game)
        favorite.delete()
        messages.success(request, f"Игра {game.title} удалена из избранного!")
    except Favorite.DoesNotExist:
        messages.error(request, "Игра не найдена в избранном!")

    referer = request.META.get("HTTP_REFERER")

    if referer:
        return redirect(referer)
    return redirect('game_detail', pk=pk)

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username = username, password = password)

            if user is not None:
                login(request, user)
                messages.success(request, f"Добро пожаловать {username}!")
                return redirect(home)
            else:
                messages.error(request, "Неверное имя пользователя или пароль")
    else:
        form = LoginForm()

    return render(request, 'games/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}! Регистрация прошла успешно")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, 'games/register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "Вы вышли из системы")
    return redirect('home')

@login_required
def profile_view(request):
    user_submissions = Submission.objects.filter(user=request.user)
    accepted_submissions = user_submissions.filter(verdict="AC")

    solved_problems_count = (
        accepted_submissions.values("problem_id").distinct().count()
    )
    total_problems_count = Problem.objects.count()

    # Сколько уникальных задач решено на каждом языке
    lang_stats = list(
        accepted_submissions.values("language_key")
        .annotate(solved_count=Count("problem_id", distinct=True))
        .order_by("-solved_count")
    )

    return render(request, "games/profile.html", {
        "solved_problems_count": solved_problems_count,
        "total_problems_count": total_problems_count,
        "lang_stats": lang_stats,
    })

@login_required
def profile_edit_view(request):
    if request.method == "POST":
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлён')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)
    
    return render(request, 'games/profile_edit.html', {'form': form})



def home(request):
    games = Game.objects.all()
    search_query = request.GET.get('search', '').strip()

    if search_query:
        q = search_query.lower().replace("ё", "е")
        matching_ids = []
        
        for game in games:
            title = (game.title or '').lower().replace("ё", "е")
            description = (game.description or '').lower().replace("ё", "е")
            genre_code = (game.genre or '').lower().replace('ё', 'е')
            genre_label = (game.get_genre_display() or '').lower().replace('ё', 'е')

            if q in title or q in description or q in genre_code or q in genre_label:
                matching_ids.append(game.id)

        games = games.filter(id__in=matching_ids)

    #if search_query:
    #    games = games.filter(
    #        Q(title__icontains   = search_query) |
    #        Q(description__icontains = search_query) |
    #        Q(genre__icontains = search_query)
    #    )
    context = {
        "games": games,
        "search_query": search_query
    }

    return render(request, 'games/home.html', context)

def game_detail(request, pk):
    game = get_object_or_404(Game, pk=pk)
    screenshots = game.screenshots.all()
    comments = game.comments.annotate(
        likes_count=Count("likes")
        ).select_related("user")
    if request.user.is_authenticated:
        user_liked_comments = CommentLike.objects.filter(
            user=request.user,
            comment__in = comments
        ).values_list('comment_id', flat = True)
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user = request.user, game=game).exists()

    rating_stats = game.ratings.aggregate(
        avg_rating = Avg('score'),
        total_ratings = Count('id')
    )

    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = Rating.objects.get(user = request.user, game=game).score
        except Rating.DoesNotExist:
            pass

    context = {
        'game': game,
        'screenshots': screenshots,
        'is_favorite': is_favorite,
        'comments': comments,
        'avg_rating': rating_stats['avg_rating'],
        'total_ratings': rating_stats['total_ratings'],
        'user_rating': user_rating,
    }

    return render(request, 'games/game_detail.html', context)

@login_required
def rate_game(request, pk):
    if request.method == "POST":
        game = get_object_or_404(Game, pk=pk)
        score = int(request.POST.get('score', 0))

        if 1 <= score <= 5:
            _, created = Rating.objects.update_or_create(
                user = request.user,
                game = game,
                defaults={'score': score}
            )

            if created:
                messages.success(request, f"Вы поставили оценку {score}★")
            else:
                messages.success(request, f"Оценка обнавлена на {score}★")
        else:
            messages.error(request, "Неверная оценка")

    return redirect('game_detail', pk=pk)

@login_required
def toggle_comment_like(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    
    like, created = CommentLike.objects.get_or_create(
        user = request.user,
        comment=comment
    )

    if not created:
        like.delete()
        messages.success(request, "Лайк убран!")
    else:
        messages.success(request, "Лайк добавлен!")
    return redirect('game_detail', pk=comment.game.pk)


COMPILER_LANGUAGES = {
    "python": {"label": "Python 3", "id": 71, "template": 'print("Привет, AlgoLab!")\n'},
    "javascript": {"label": "JavaScript (Node.js)", "id": 63, "template": 'console.log("Привет, AlgoLab!");\n'},
    "cpp": {"label": "C++ (GCC)", "id": 54, "template": '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello!" << endl;\n    return 0;\n}\n'},
}


def _to_b64(value):
    if value is None:
        return None
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def _from_b64(value):
    if not value:
        return ""
    return base64.b64decode(value).decode("utf-8", errors="replace")


def compiler_view(request):
    return render(request, "games/compiler.html", {
        "languages": COMPILER_LANGUAGES,
        "default_lang": "python",
        "default_code": COMPILER_LANGUAGES["python"]["template"],
    })


@require_POST
def run_code(request):
    lang_key = request.POST.get("language", "python")
    source_code = request.POST.get("code", "")
    stdin = request.POST.get("stdin", "")

    if not source_code.strip():
        return JsonResponse({"error": "Напиши код перед запуском."}, status=400)

    if len(source_code) > 20000:
        return JsonResponse({"error": "Код слишком длинный (максимум 20 000 символов)."}, status=400)

    lang_info = COMPILER_LANGUAGES.get(lang_key)
    if not lang_info:
        return JsonResponse({"error": "Неподдерживаемый язык."}, status=400)

    headers = {"Content-Type": "application/json"}
    if settings.JUDGE0_RAPIDAPI_KEY:
        headers["X-RapidAPI-Key"] = settings.JUDGE0_RAPIDAPI_KEY
        headers["X-RapidAPI-Host"] = settings.JUDGE0_RAPIDAPI_HOST
    if settings.JUDGE0_AUTH_TOKEN:
        headers["X-Auth-Token"] = settings.JUDGE0_AUTH_TOKEN

    payload = {
        "language_id": lang_info["id"],
        "source_code": _to_b64(source_code),
        "stdin": _to_b64(stdin),
        "cpu_time_limit": 2,
        "memory_limit": 128000,
    }

    try:
        resp = requests.post(
            f"{settings.JUDGE0_URL.rstrip('/')}/submissions",
            params={"base64_encoded": "true", "wait": "true"},
            json=payload,
            headers=headers,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        return JsonResponse({"error": f"Ошибка запроса к Judge0: {exc}"}, status=502)

    return JsonResponse({
        "status": (data.get("status") or {}).get("description", ""),
        "stdout": _from_b64(data.get("stdout")),
        "stderr": _from_b64(data.get("stderr")),
        "compile_output": _from_b64(data.get("compile_output")),
        "time": data.get("time"),
        "memory": data.get("memory"),
    })