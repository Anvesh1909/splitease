def unread(request):
    user = request.user
    return {
        "unread": user.notes.filter(read=False).count() if user.is_authenticated else 0
    }
