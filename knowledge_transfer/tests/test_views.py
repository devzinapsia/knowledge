import io
import zipfile

from odoo.tests import HttpCase, TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestKnowledgeTransferViews(TransactionCase):

    def test_views_load(self):
        for model in ("knowledge.transfer.export.wizard", "knowledge.transfer.import.wizard"):
            with self.subTest(model=model):
                self.assertTrue(self.env[model].get_view(view_type="form")["arch"])

    def test_access_rights(self):
        user = new_test_user(self.env, login="kt_plain_user", groups="base.group_user")
        admin = new_test_user(self.env, login="kt_system", groups="base.group_user,base.group_system")
        for model in ("knowledge.transfer.export.wizard", "knowledge.transfer.import.wizard"):
            for operation in ("read", "write", "create", "unlink"):
                with self.subTest(model=model, operation=operation):
                    self.assertFalse(self.env[model].with_user(user).has_access(operation))
                    self.assertTrue(self.env[model].with_user(admin).has_access(operation))


@tagged("post_install", "-at_install")
class TestKnowledgeTransferDownload(HttpCase):

    def test_exported_zip_is_downloaded(self):
        admin = new_test_user(self.env, login="kt_download", groups="base.group_user,base.group_system")
        article = self.env["knowledge.article"].with_user(admin).article_create("Downloaded article")
        wizard = self.env["knowledge.transfer.export.wizard"].with_user(admin).create(
            {"article_ids": [(6, 0, article.ids)]})
        url = wizard.action_export()["url"]
        self.authenticate("kt_download", "kt_download")
        response = self.url_open(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(wizard.zip_filename, response.headers["Content-Disposition"])
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            self.assertIn("manifest.json", archive.namelist())
