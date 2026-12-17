from django.test import Client, TestCase
from .models import StudySet


class Workflow(TestCase):
    def test_round_trip(self):
        self.assertContains(self.client.get('/'), 'Try sample notes')
        source = 'Memory stores data for programs. A kernel manages memory. Scheduling assigns processor time.'
        response = self.client.post('/', {'source':source, 'length':'1'}, follow=True)
        item = StudySet.objects.get()
        self.assertContains(response, 'Quick quiz')
        self.assertEqual(len(item.result['summary']), 1)
        url = response.request['PATH_INFO']
        self.assertEqual(Client().get(url).status_code, 404)
        answers = {str(i):q['answer'] for i,q in enumerate(item.result['questions'])}
        self.assertContains(self.client.post(url, answers), 'Your score 3/3')
        self.assertContains(self.client.post(url, {}), 'Best 3/3')
        self.client.post(url, {'delete':''})
        self.assertFalse(StudySet.objects.exists())

    def test_short_input(self):
        self.assertContains(self.client.post('/', {'source':'Hi'}), '20,000')

    def test_escape(self):
        source = '<script>alert(1)</script> Computers process information. Memory stores information.'
        page = self.client.post('/', {'source':source}, follow=True)
        self.assertContains(page, '&lt;script&gt;')
