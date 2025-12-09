from django.urls import path
from . import views


urlpatterns = [
    path('rooms/', views.ChatRoomListView.as_view(), name='chat-room-list'),
    path('rooms/<int:pk>/messages/', views.ChatRoomMessagesView.as_view(), name='chat-message-list'),
    path('rooms/<int:pk>/send/', views.ChatSendMessageView.as_view(), name='chat-send-message'),
    path('rooms/<int:pk>/online-count/', views.ChatRoomOnlineCountView.as_view(), name='chat-room-online-count'),
    path('forbidden-words/', views.ChatForbiddenWordListView.as_view(), name='chat-forbidden-word-list'),
    path('emojis/', views.ChatEmojiListView.as_view(), name='chat-emoji-list'),
    path('emojis/create/', views.ChatEmojiCreateView.as_view(), name='chat-emoji-create'),
    path('emojis/<int:pk>/delete/', views.ChatEmojiDeleteView.as_view(), name='chat-emoji-delete'),
]

