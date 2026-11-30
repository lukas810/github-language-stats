
def calculate_statistics(repository_data):

    language_totals = {}

    for languages in repository_data:
        for language, byte_count in languages.items():

            language_totals[language] = (
                language_totals.get(language, 0)
                + byte_count
            )

    return dict(
        sorted(
            language_totals.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )
