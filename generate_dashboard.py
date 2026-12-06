
    # Language distribution
    language_bars = ""
    language_legend = ""
    current_x = 40
    bar_width = 720

    for language, size in top_languages:
        width = bar_width * size / total_bytes

        color = (
            COLORS["overlay"]
            if language == "Other"
            else language_color(language)
        )

        language_bars += f"""
        <rect x="{current_x:.2f}" y="185"
          width="{width:.2f}" height="12"
          rx="4" fill="{color}"/>
        """

        current_x += width

    # Language legend
    for index, (language, size) in enumerate(top_languages):
        percentage = size / total_bytes * 100

        color = (
            COLORS["overlay"]
            if language == "Other"
            else language_color(language)
        )

        y = 232 + index * 25

        language_legend += f"""
        <circle cx="50" cy="{y - 4}" r="5" fill="{color}"/>
        {svg_text(65, y, language, 11)}
        {svg_text(350, y, f"{percentage:.1f}%", 11, COLORS["subtext"])}
        """
