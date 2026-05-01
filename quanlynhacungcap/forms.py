from django import forms
from .models import NhaCungCap

class NhaCungCapForm(forms.ModelForm):
    class Meta:
        model = NhaCungCap
        fields = ['ten_ncc', 'dia_chi', 'so_dien_thoai', 'email', 'trang_thai']
        
    def clean_so_dien_thoai(self):
        sdt = self.cleaned_data.get('so_dien_thoai')
        if sdt and not sdt.isdigit():
            raise forms.ValidationError("Số điện thoại chỉ được chứa chữ số.")
        if sdt and (len(sdt) < 10 or len(sdt) > 11):
            raise forms.ValidationError("Số điện thoại phải từ 10 đến 11 số.")
        return sdt

    def clean_ten_ncc(self):
        ten = self.cleaned_data.get('ten_ncc')
        if not ten:
            raise forms.ValidationError("Tên nhà cung cấp không được để trống.")
        return ten
