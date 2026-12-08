
from celery_config import celery_app


# Test background task
@celery_app.task(name='gradex.test_task')
def test_task(a, b):

    result = a + b

    return {
        'message': 'GradeX background task executed successfully',
        'a': a,
        'b': b,
        'result': result
    }
