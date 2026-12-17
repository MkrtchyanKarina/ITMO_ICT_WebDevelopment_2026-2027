GROUPS = (
    ('01. Авторизация и пользователи', ('/auth/',)),
    ('02. Авторы', ('/api/authors/',)),
    ('03. Издательства и разделы', ('/api/publishers/', '/api/sections/')),
    ('04. Книги и шифры', ('/api/books/', '/api/book-ciphers/')),
    ('05. Связи книг с авторами', ('/api/book-authors/',)),
    ('06. Экземпляры', ('/api/copies/',)),
    ('07. Читальные залы', ('/api/reading-rooms/',)),
    ('08. Размещение экземпляров', ('/api/copy-rooms/',)),
    ('09. Читатели и билеты', ('/api/readers/', '/api/reader-tickets/')),
    ('10. Закрепление читателей за залами', ('/api/reader-rooms/',)),
    ('11. Выдачи и возвраты', ('/api/loans/',)),
    ('12. Отчёты', ('/api/reports/',)),
)


def group_endpoints(result, generator, request, public):
    for path, path_item in result.get('paths', {}).items():
        if path.startswith('/api/books/') and path.endswith('/copies-by-room/'):
            tag = GROUPS[7][0]
        else:
            tag = next((name for name, prefixes in GROUPS if path.startswith(prefixes)), None)
        if tag:
            for method, operation in path_item.items():
                if method in {'get', 'post', 'put', 'patch', 'delete', 'head', 'options', 'trace'}:
                    operation['tags'] = [tag]
    result['tags'] = [{'name': name} for name, _ in GROUPS]
    return result
