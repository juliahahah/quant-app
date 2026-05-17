import unittest
from unittest.mock import patch, MagicMock
import requests
from src.notifier import send_telegram_message

class TestNotifier(unittest.TestCase):
    @patch('requests.post')
    def test_send_telegram_message_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'ok': True, 'result': {'message_id': 123}}
        mock_post.return_value = mock_response

        token = 'test_token'
        chat_id = '12345'
        message = 'Test message'
        result = send_telegram_message(token, chat_id, message)
        
        self.assertEqual(result, {'ok': True, 'result': {'message_id': 123}})
        mock_post.assert_called_once_with(
            'https://api.telegram.org/bottest_token/sendMessage',
            data={'chat_id': '12345', 'text': 'Test message'}
        )

    @patch('requests.post')
    def test_send_telegram_message_failure(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {'ok': False, 'error_code': 400, 'description': 'Bad Request'}
        mock_response.raise_for_status.side_effect = requests.HTTPError("400 error")
        mock_post.return_value = mock_response

        token = 'test_token'
        chat_id = '12345'
        message = 'Test message'
        result = send_telegram_message(token, chat_id, message)
        
        self.assertIsNone(result)
        mock_post.assert_called_once_with(
            'https://api.telegram.org/bottest_token/sendMessage',
            data={'chat_id': '12345', 'text': 'Test message'}
        )

if __name__ == '__main__':
    unittest.main()