from django.contrib import admin
from django.core.exceptions import ValidationError
from django.contrib import messages
from django import forms
from .models import Pedido, Producto

# Formulario personalizado para Pedido que maneja la lógica de saldo
class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        # Captura la solicitud HTTP para poder usar 'messages' después
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    # Lógica de validación antes de guardar
    def clean(self):
        cleaned_data = super().clean()
        productos = cleaned_data.get('productos', [])
        cliente = cleaned_data.get('cliente')

        if not productos or not cliente:
            return cleaned_data

        # Calcula el total del pedido
        total = sum(p.precio for p in productos)
        self._total_calculado = total # Almacena el total para usarlo en save()

        # Verifica si el cliente tiene saldo suficiente
        if cliente.saldo < total:
            raise ValidationError(
                f"Saldo insuficiente. El cliente tiene ${cliente.saldo:.2f} y el pedido cuesta ${total:.2f}."
            )

        return cleaned_data
    
    # Lógica de guardado que descuenta el saldo
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.total = getattr(self, '_total_calculado', 0)

        if commit:
            instance.save()
            self.save_m2m() # Guarda la relación ManyToMany (productos)
            
            # Descuenta el saldo del cliente
            cliente = instance.cliente
            cliente.saldo -= instance.total
            cliente.save()

            # Muestra un mensaje de éxito en el panel de administración
            if self.request:
                messages.success(self.request, f"Pedido creado. Se descontaron ${instance.total:.2f} del saldo del cliente.")

        return instance
    
# Clase Admin que usa el formulario personalizado
class PedidoAdmin(admin.ModelAdmin):
    form = PedidoForm
    # Oculta el campo 'total' ya que se calcula y se establece en el formulario
    exclude = ('total',)
    # Permite seleccionar productos con un widget más amigable
    filter_horizontal = ('productos',)

    # Método para inyectar el objeto 'request' al formulario
    def get_form(self, request, obj=None, **kwargs):
        form_class = super().get_form(request, obj, **kwargs)
        class FormWithRequest(form_class):
            def __new__(cls, *args, **kw):
                kw['request'] = request
                return form_class(*args, **kw)
        return FormWithRequest

    # Sobreescribe save_related ya que la lógica de saldo está en PedidoForm.save()
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
    
# Registra el modelo Pedido con su clase de administración personalizada
admin.site.register(Pedido, PedidoAdmin)