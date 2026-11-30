import asyncio

from actions.university_email_receiver import (
    check_new_university_emails,
    prepare_emails_for_analysis,
    analyze_university_emails,
    parse_analysis_result,
    merge_email_analysis,
    summarize_analysis,
)


async def check_university_emails(
    memory,
    player=None
):
    """
    Vérifie les nouveaux e-mails universitaires,
    les analyse avec Gemini et mémorise le résultat.
    """

    try:
        if player:
            player.write_log(
                "[University Email] Vérification des mails..."
            )

        # 1. Récupération des mails
        emails = await asyncio.to_thread(
            check_new_university_emails
        )

        if not emails:
            return (
                "Aucun nouveau message universitaire "
                "non lu."
            )

        # 2. Préparation
        prepared_emails = prepare_emails_for_analysis(
            emails
        )

        # 3. Analyse Gemini
        raw_result = await asyncio.to_thread(
            analyze_university_emails,
            prepared_emails
        )

        # 4. Conversion JSON
        analysis = parse_analysis_result(
            raw_result
        )

        # 5. Fusion avec les données originales
        merged_emails = merge_email_analysis(
            emails,
            analysis
        )

        # 6. Stockage en mémoire
        memory.set_emails(
            merged_emails
        )

        # 7. Comptage
        summary = summarize_analysis(
            analysis
        )

        if player:
            player.write_log(
                "[University Email] "
                f"{summary['total']} messages analysés."
            )

        # 8. Résultat destiné à Gemini
        return (
            f"{summary['total']} messages universitaires "
            f"ont été analysés. "
            f"{summary['important']} sont importants, "
            f"{summary['urgent']} sont urgents et "
            f"{summary['normal']} sont normaux."
        )

    except Exception as e:
        error = (
            "Erreur lors de la vérification "
            f"des messages universitaires : {e}"
        )

        print(f"[University Email] {error}")

        if player:
            player.write_log(
                f"[University Email] {error}"
            )

        return error

if __name__ == "__main__":
    import asyncio

    from actions.university_email_memory import (
        UniversityEmailMemory
    )

    async def test():
        memory = UniversityEmailMemory()

        result = await check_university_emails(
            memory
        )

        print("\n" + "=" * 60)
        print("RÉSULTAT")
        print("=" * 60)
        print(result)

        print("\nMémoire :")

        for email in memory.get_all():
            print(
                f"{email['id']} | "
                f"{email['importance']} | "
                f"{email['subject']}"
            )

    asyncio.run(test())