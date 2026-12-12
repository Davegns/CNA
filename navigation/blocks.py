from wagtail import blocks


class FooterLinkBlock(blocks.StructBlock):
    label = blocks.CharBlock()
    url = blocks.CharBlock(required=False, help_text="Internal path such as /about/ or a full external URL.")
    page = blocks.PageChooserBlock(required=False)

    class Meta:
        icon = "link"
        label = "Link"
        template = "navigation/footer_link.html"

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context=parent_context)
        page = value.get("page")
        href = page.url if page else (value.get("url") or "#")
        context.update(
            href=href,
            is_external=href.startswith("http"),
            label=value.get("label"),
        )
        return context


class FooterLinksBlock(blocks.StreamBlock):
    link = FooterLinkBlock()

    class Meta:
        icon = "list-ul"
        label = "Links"
