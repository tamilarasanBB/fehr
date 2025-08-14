
import datetime
from django.shortcuts import render, redirect
from .forms import *
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.forms import formset_factory
from django.forms import modelformset_factory
from mainapp.views import *

from datetime import datetime, timedelta

# from .forms import LeaveRequestLiveForm  # Adjust the import path according to your project structure


APP_NAME = __name__.split('.')[0]

BASEURL = settings.BASEURL

ENDPOINT = 'micro-service/'


# def create_leaveapproval1(leave_request, status_level, comments):
#     """
#     Approves or rejects a leave request and calculates the leave balance and LOP on approval.
#     """
#     request = get_current_request()
#     if not request.user.is_authenticated:
#         return error('Login required')

#     a = request.user.id

#     data = {
#         'leave_request': leave_request,
#         'approved_by': a,
#         'status_level': status_level,
#         'comments': comments,
#     }

#     data['code'] = generate_random_id('ABC')
#     data_create = data.copy()
#     data_create['code'] = generate_random_id('ABC')
#     data_create['record_type'] = 'create'

#     # Initialize the serializer with the data
#     serializer_temp = LeaveApprovalTempSerializer(data=data_create)
#     serializer_live = LeaveApprovalLiveSerializer(data=data)

#     if serializer_live.is_valid() and serializer_temp.is_valid():
#         temp_instance = serializer_temp.save()
#         record_id = temp_instance.pk
#         # Call auditing and authorization functions if needed
#         is_audit = model_audit(request, APP_NAME, 'LeaveApproval', record_id)
#         is_authorization = self_authorization(request, APP_NAME, 'LeaveApproval', record_id, temp_instance.record_type)

#         # Fetch the leave request instance
#         leave_request_instance = LeaveRequestLive.objects.get(pk=leave_request)

#         # If status is 'approved', perform the leave balance and LOP calculation
#         if status_level == 'approved':
#             leave_balance = LeaveBalanceLive.objects.get(staff=leave_request_instance.staff, leave_type=leave_request_instance.leave_type)

#             # Check if available balance is greater than or equal to the requested days
#             if leave_request_instance.no_of_days <= leave_balance.available_balance:
#                 leave_balance.available_balance -= leave_request_instance.no_of_days
#                 lop_value = 0  # No LOP if balance is sufficient
#             else:
#                 lop_value = leave_request_instance.no_of_days - leave_balance.available_balance
#                 leave_balance.available_balance = 0  # All available balance is used

#             # Update the leave balance and leave request
#             leave_balance.save()
#             leave_request_instance.LOP = lop_value
#             leave_request_instance.status_level = status_level
#             leave_request_instance.save()

#             return success(f'Leave request approved and LOP calculated: {leave_request_instance}')
#         else:
#             leave_request_instance.status_level = status_level
#             leave_request_instance.save()

#             return success(f'Successfully updated leave request status to {status_level}')

#     else:
#         errors = {
#             'temp_errors': serializer_temp.errors,
#             'live_errors': serializer_live.errors,
#         }
#         return error(f"Error: {errors}")


@custom_login_required
def team_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            member_records = response['data']
        else:
            print('Data not found in response')
        form=TeamLiveForm(member_choice=member_records)
        
        if request.method == 'POST':
            form = TeamLiveForm(request.POST,files = request.FILES,member_choice=member_records)
            # temp_form = TeamTempForm(request.POST,files = request.FILES,member_choice=member_records)
            if form.is_valid() :
                MSID= get_service_plan('create team')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('team_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Team', 'team': 'active', 'team_show': 'show'
        }
        template_name = 'team_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def team_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view team')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Team', 'team': 'active', 'team_show': 'show'
        }
        template_name = 'team_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def team_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa team')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Team',
            "team_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            member_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Team',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('team_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('team_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Team')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('team_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('team_list')
            
            form = TeamLiveForm(request.POST, inintial=master_view['team'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Team'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('team_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Team', 'team': 'active', 'team_show': 'show'
                }
                template_name = 'team_create.html'
                return render(request, template_name, context)
        else:
            #form = TeamTempPAForm(initial=master_view['Team'])
            form = TeamLiveForm(
                initial={**master_view['team'],"member":master_view["team"]["member"]	if	master_view["team"]["member"]	else	None},
                member_choice=member_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Team',
            "pa": True, 'team': 'active', 'team_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'team_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def team_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            member_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Team'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('team_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('team_list')
        

        MSID= get_service_plan('view team tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "team_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view team live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "team_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update team temp')
            if MSID is None:
                print('MISID not found')
            form = TeamLiveUpdateForm(request.POST,member_choice=member_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('team_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TeamLiveUpdateForm(initial=master_type_live,member_choice=member_records)
            if master_type_temp and master_type_live:
                form = TeamLiveUpdateForm(initial=master_type_temp,member_choice=member_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Team', 'team': 'active', 'team_show': 'show'
            }
            template_name = 'team_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def team_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            member_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view team single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TeamLiveForm(initial=record)  

        if record:
            form = TeamLiveForm(initial=record,member_choice=member_records)
        else:
            form = TeamLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Team', 'team': 'active', 'team_show': 'show'
        }
        template_name = 'team_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def team_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Team'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('team_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('team_list')
        
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            member_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete team')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Team',
            "team_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('team_list')
        if workflow_authorize is True:
            return redirect('team_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Team'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('team_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('team_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Team')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('team_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('team_list')
            
            form = TeamLiveForm(request.POST, inintial=record['Team'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Team'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('team_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'team_create.html'
                return render(request, template_name, context)
        else:
            #form = TeamTempPAForm(initial=record)
            form = TeamLiveForm(
                initial={**record['Team'],},
                member_choice=member_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Team',
            'data':record,
            "pa": True, 'team': 'active', 'team_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'team_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def team_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Team entry and move it to the live table.
    Retrieves the entry from TeamTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TeamLive
    and an optional history record is created in TeamHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Team entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Team'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('team_list') 
            return redirect('team_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'team_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def department_create(request):
    try:
        token = request.session['user_token']
        form=DepartmentLiveForm()
        
        if request.method == 'POST':
            form = DepartmentLiveForm(request.POST,files = request.FILES,)
            # temp_form = DepartmentTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create department')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('department_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Department', 'department': 'active', 'department_show': 'show'
        }
        template_name = 'department_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def department_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view department')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Department', 'department': 'active', 'department_show': 'show'
        }
        template_name = 'department_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def department_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa department')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Department',
            "department_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Department',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('department_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('department_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Department')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('department_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('department_list')
            
            form = DepartmentLiveForm(request.POST, inintial=master_view['department'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Department'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('department_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Department', 'department': 'active', 'department_show': 'show'
                }
                template_name = 'department_create.html'
                return render(request, template_name, context)
        else:
            #form = DepartmentTempPAForm(initial=master_view['Department'])
            form = DepartmentLiveForm(
                initial={**master_view['department'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Department',
            "pa": True, 'department': 'active', 'department_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'department_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def department_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Department'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('department_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('department_list')
        

        MSID= get_service_plan('view department tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "department_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view department live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "department_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update department temp')
            if MSID is None:
                print('MISID not found')
            form = DepartmentLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('department_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = DepartmentLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = DepartmentLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Department', 'department': 'active', 'department_show': 'show'
            }
            template_name = 'department_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def department_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view department single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = DepartmentLiveForm(initial=record)  

        if record:
            form = DepartmentLiveForm(initial=record,)
        else:
            form = DepartmentLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Department', 'department': 'active', 'department_show': 'show'
        }
        template_name = 'department_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def department_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Department'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('department_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('department_list')
        

        MSID= get_service_plan('delete department')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Department',
            "department_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('department_list')
        if workflow_authorize is True:
            return redirect('department_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Department'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('department_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('department_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Department')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('department_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('department_list')
            
            form = DepartmentLiveForm(request.POST, inintial=record['Department'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Department'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('department_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'department_create.html'
                return render(request, template_name, context)
        else:
            #form = DepartmentTempPAForm(initial=record)
            form = DepartmentLiveForm(
                initial={**record['Department'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Department',
            'data':record,
            "pa": True, 'department': 'active', 'department_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'department_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def department_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Department entry and move it to the live table.
    Retrieves the entry from DepartmentTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to DepartmentLive
    and an optional history record is created in DepartmentHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Department entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Department'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('department_list') 
            return redirect('department_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'department_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def leavetype_create(request):
    try:
        token = request.session['user_token']
        form=LeaveTypeLiveForm()
        
        if request.method == 'POST':
            form = LeaveTypeLiveForm(request.POST,files = request.FILES,)
            # temp_form = LeaveTypeTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create leavetype')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'LeaveType', 'leavetype': 'active', 'leavetype_show': 'show'
        }
        template_name = 'leavetype_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavetype_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view leavetype')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'LeaveType', 'leavetype': 'active', 'leavetype_show': 'show'
        }
        template_name = 'leavetype_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavetype_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa leavetype')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'LeaveType',
            "leavetype_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveType',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leavetype_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data LeaveType')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leavetype_list')
            
            form = LeaveTypeLiveForm(request.POST, inintial=master_view['leavetype'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'LeaveType', 'leavetype': 'active', 'leavetype_show': 'show'
                }
                template_name = 'leavetype_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveTypeTempPAForm(initial=master_view['LeaveType'])
            form = LeaveTypeLiveForm(
                initial={**master_view['leavetype'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveType',
            "pa": True, 'leavetype': 'active', 'leavetype_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leavetype_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavetype_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'LeaveType'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leavetype_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leavetype_list')
        

        MSID= get_service_plan('view leavetype tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leavetype_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view leavetype live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leavetype_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update leavetype temp')
            if MSID is None:
                print('MISID not found')
            form = LeaveTypeLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('leavetype_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = LeaveTypeLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = LeaveTypeLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'LeaveType', 'leavetype': 'active', 'leavetype_show': 'show'
            }
            template_name = 'leavetype_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavetype_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view leavetype single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = LeaveTypeLiveForm(initial=record)  

        if record:
            form = LeaveTypeLiveForm(initial=record,)
        else:
            form = LeaveTypeLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'LeaveType', 'leavetype': 'active', 'leavetype_show': 'show'
        }
        template_name = 'leavetype_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavetype_delete(request, pk):
    print("********&&&&&&&&&&")
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'LeaveType'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        print("json_data@@@@@@@@@@@@",json_data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        print("response@@@@@@@@@@@@",response)

        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leavetype_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leavetype_list')
        

        MSID= get_service_plan('delete leavetype')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'LeaveType',
            "leavetype_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        print("aaaaaaaaaaaa",data)
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('leavetype_list')
        if workflow_authorize is True:
            return redirect('leavetype_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leavetype_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete LeaveType')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leavetype_list')
            
            form = LeaveTypeLiveForm(request.POST, inintial=record['LeaveType'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavetype_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'leavetype_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveTypeTempPAForm(initial=record)
            form = LeaveTypeLiveForm(
                initial={**record['LeaveType'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveType',
            'data':record,
            "pa": True, 'leavetype': 'active', 'leavetype_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leavetype_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def leavetype_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing LeaveType entry and move it to the live table.
    Retrieves the entry from LeaveTypeTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to LeaveTypeLive
    and an optional history record is created in LeaveTypeHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the LeaveType entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'LeaveType'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('leavetype_list') 
            return redirect('leavetype_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'leavetype_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def schemename_create(request):
    try:
        token = request.session['user_token']
        form=SchemeNameLiveForm()
        
        if request.method == 'POST':
            form = SchemeNameLiveForm(request.POST,files = request.FILES,)
            # temp_form = SchemeNameTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create schemename')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'SchemeName', 'schemename': 'active', 'schemename_show': 'show'
        }
        template_name = 'schemename_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def schemename_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view schemename')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'SchemeName', 'schemename': 'active', 'schemename_show': 'show'
        }
        template_name = 'schemename_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def schemename_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa schemename')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'SchemeName',
            "schemename_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SchemeName',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('schemename_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data SchemeName')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('schemename_list')
            
            form = SchemeNameLiveForm(request.POST, inintial=master_view['schemename'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SchemeName'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'SchemeName', 'schemename': 'active', 'schemename_show': 'show'
                }
                template_name = 'schemename_create.html'
                return render(request, template_name, context)
        else:
            #form = SchemeNameTempPAForm(initial=master_view['SchemeName'])
            form = SchemeNameLiveForm(
                initial={**master_view['schemename'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'SchemeName',
            "pa": True, 'schemename': 'active', 'schemename_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'schemename_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def schemename_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'SchemeName'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('schemename_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('schemename_list')
        

        MSID= get_service_plan('view schemename tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "schemename_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view schemename live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "schemename_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update schemename temp')
            if MSID is None:
                print('MISID not found')
            form = SchemeNameLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('schemename_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = SchemeNameLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = SchemeNameLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'SchemeName', 'schemename': 'active', 'schemename_show': 'show'
            }
            template_name = 'schemename_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def schemename_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view schemename single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = SchemeNameLiveForm(initial=record)  

        if record:
            form = SchemeNameLiveForm(initial=record,)
        else:
            form = SchemeNameLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'SchemeName', 'schemename': 'active', 'schemename_show': 'show'
        }
        template_name = 'schemename_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def schemename_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'SchemeName'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('schemename_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('schemename_list')
        

        MSID= get_service_plan('delete schemename')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'SchemeName',
            "schemename_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('schemename_list')
        if workflow_authorize is True:
            return redirect('schemename_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SchemeName'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('schemename_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete SchemeName')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('schemename_list')
            
            form = SchemeNameLiveForm(request.POST, inintial=record['SchemeName'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SchemeName'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('schemename_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'schemename_create.html'
                return render(request, template_name, context)
        else:
            #form = SchemeNameTempPAForm(initial=record)
            form = SchemeNameLiveForm(
                initial={**record['SchemeName'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'SchemeName',
            'data':record,
            "pa": True, 'schemename': 'active', 'schemename_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'schemename_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def schemename_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing SchemeName entry and move it to the live table.
    Retrieves the entry from SchemeNameTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to SchemeNameLive
    and an optional history record is created in SchemeNameHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the SchemeName entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'SchemeName'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('schemename_list') 
            return redirect('schemename_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'schemename_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def designation_create(request):
    try:
        token = request.session['user_token']
        form=DesignationLiveForm()
        
        if request.method == 'POST':
            form = DesignationLiveForm(request.POST,files = request.FILES,)
            # temp_form = DesignationTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create designation')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Designation', 'designation': 'active', 'designation_show': 'show'
        }
        template_name = 'designation_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def designation_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view designation')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Designation', 'designation': 'active', 'designation_show': 'show'
        }
        template_name = 'designation_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def designation_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa designation')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Designation',
            "designation_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Designation',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('designation_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Designation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('designation_list')
            
            form = DesignationLiveForm(request.POST, inintial=master_view['designation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Designation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Designation', 'designation': 'active', 'designation_show': 'show'
                }
                template_name = 'designation_create.html'
                return render(request, template_name, context)
        else:
            #form = DesignationTempPAForm(initial=master_view['Designation'])
            form = DesignationLiveForm(
                initial={**master_view['designation'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Designation',
            "pa": True, 'designation': 'active', 'designation_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'designation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def designation_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Designation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('designation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('designation_list')
        

        MSID= get_service_plan('view designation tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "designation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view designation live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "designation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update designation temp')
            if MSID is None:
                print('MISID not found')
            form = DesignationLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('designation_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = DesignationLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = DesignationLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Designation', 'designation': 'active', 'designation_show': 'show'
            }
            template_name = 'designation_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def designation_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view designation single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = DesignationLiveForm(initial=record)  

        if record:
            form = DesignationLiveForm(initial=record,)
        else:
            form = DesignationLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Designation', 'designation': 'active', 'designation_show': 'show'
        }
        template_name = 'designation_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def designation_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Designation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('designation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('designation_list')
        

        MSID= get_service_plan('delete designation')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Designation',
            "designation_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('designation_list')
        if workflow_authorize is True:
            return redirect('designation_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Designation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('designation_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Designation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('designation_list')
            
            form = DesignationLiveForm(request.POST, inintial=record['Designation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Designation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('designation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'designation_create.html'
                return render(request, template_name, context)
        else:
            #form = DesignationTempPAForm(initial=record)
            form = DesignationLiveForm(
                initial={**record['Designation'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Designation',
            'data':record,
            "pa": True, 'designation': 'active', 'designation_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'designation_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def designation_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Designation entry and move it to the live table.
    Retrieves the entry from DesignationTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to DesignationLive
    and an optional history record is created in DesignationHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Designation entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Designation'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('designation_list') 
            return redirect('designation_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'designation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def shiftmaster_create(request):
    try:
        token = request.session['user_token']
        form=ShiftMasterLiveForm()
        
        if request.method == 'POST':
            form = ShiftMasterLiveForm(request.POST,files = request.FILES,)
            # temp_form = ShiftMasterTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create shiftmaster')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['from_time'] is not None:                
                                    cleaned_data['from_time'] = cleaned_data['from_time'].strftime('%H:%M:%S')
                if cleaned_data['to_time'] is not None:                
                                    cleaned_data['to_time'] = cleaned_data['to_time'].strftime('%H:%M:%S')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'ShiftMaster', 'shiftmaster': 'active', 'shiftmaster_show': 'show'
        }
        template_name = 'shiftmaster_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def shiftmaster_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view shiftmaster')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'ShiftMaster', 'shiftmaster': 'active', 'shiftmaster_show': 'show'
        }
        template_name = 'shiftmaster_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def shiftmaster_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa shiftmaster')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'ShiftMaster',
            "shiftmaster_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'ShiftMaster',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('shiftmaster_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data ShiftMaster')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('shiftmaster_list')
            
            form = ShiftMasterLiveForm(request.POST, inintial=master_view['shiftmaster'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'ShiftMaster'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'ShiftMaster', 'shiftmaster': 'active', 'shiftmaster_show': 'show'
                }
                template_name = 'shiftmaster_create.html'
                return render(request, template_name, context)
        else:
            #form = ShiftMasterTempPAForm(initial=master_view['ShiftMaster'])
            form = ShiftMasterLiveForm(
                initial={**master_view['shiftmaster'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'ShiftMaster',
            "pa": True, 'shiftmaster': 'active', 'shiftmaster_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'shiftmaster_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def shiftmaster_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'ShiftMaster'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('shiftmaster_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('shiftmaster_list')
        

        MSID= get_service_plan('view shiftmaster tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "shiftmaster_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view shiftmaster live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "shiftmaster_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update shiftmaster temp')
            if MSID is None:
                print('MISID not found')
            form = ShiftMasterLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['from_time'] is not None:                
                                    cleaned_data['from_time'] = cleaned_data['from_time'].strftime('%H:%M:%S')
                if cleaned_data['to_time'] is not None:                
                                    cleaned_data['to_time'] = cleaned_data['to_time'].strftime('%H:%M:%S')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('shiftmaster_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = ShiftMasterLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = ShiftMasterLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'ShiftMaster', 'shiftmaster': 'active', 'shiftmaster_show': 'show'
            }
            template_name = 'shiftmaster_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def shiftmaster_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view shiftmaster single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = ShiftMasterLiveForm(initial=record)  

        if record:
            form = ShiftMasterLiveForm(initial=record,)
        else:
            form = ShiftMasterLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'ShiftMaster', 'shiftmaster': 'active', 'shiftmaster_show': 'show'
        }
        template_name = 'shiftmaster_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def shiftmaster_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'ShiftMaster'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('shiftmaster_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('shiftmaster_list')
        

        MSID= get_service_plan('delete shiftmaster')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'ShiftMaster',
            "shiftmaster_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('shiftmaster_list')
        if workflow_authorize is True:
            return redirect('shiftmaster_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'ShiftMaster'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('shiftmaster_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete ShiftMaster')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('shiftmaster_list')
            
            form = ShiftMasterLiveForm(request.POST, inintial=record['ShiftMaster'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'ShiftMaster'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('shiftmaster_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'shiftmaster_create.html'
                return render(request, template_name, context)
        else:
            #form = ShiftMasterTempPAForm(initial=record)
            form = ShiftMasterLiveForm(
                initial={**record['ShiftMaster'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'ShiftMaster',
            'data':record,
            "pa": True, 'shiftmaster': 'active', 'shiftmaster_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'shiftmaster_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def shiftmaster_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing ShiftMaster entry and move it to the live table.
    Retrieves the entry from ShiftMasterTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to ShiftMasterLive
    and an optional history record is created in ShiftMasterHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the ShiftMaster entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'ShiftMaster'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('shiftmaster_list') 
            return redirect('shiftmaster_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'shiftmaster_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def trainingtype_create(request):
    try:
        token = request.session['user_token']
        form=TrainingTypeLiveForm()
        
        if request.method == 'POST':
            form = TrainingTypeLiveForm(request.POST,files = request.FILES,)
            # temp_form = TrainingTypeTempForm(request.POST,files = request.FILES,)
            if form.is_valid() :
                MSID= get_service_plan('create trainingtype')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'TrainingType', 'trainingtype': 'active', 'trainingtype_show': 'show'
        }
        template_name = 'trainingtype_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingtype_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view trainingtype')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingType', 'trainingtype': 'active', 'trainingtype_show': 'show'
        }
        template_name = 'trainingtype_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingtype_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa trainingtype')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TrainingType',
            "trainingtype_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']


        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingType',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingtype_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TrainingType')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingtype_list')
            
            form = TrainingTypeLiveForm(request.POST, inintial=master_view['trainingtype'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TrainingType', 'trainingtype': 'active', 'trainingtype_show': 'show'
                }
                template_name = 'trainingtype_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingTypeTempPAForm(initial=master_view['TrainingType'])
            form = TrainingTypeLiveForm(
                initial={**master_view['trainingtype'],},
                 # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingType',
            "pa": True, 'trainingtype': 'active', 'trainingtype_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingtype_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingtype_update(request, code):
    try:

        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TrainingType'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingtype_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingtype_list')
        

        MSID= get_service_plan('view trainingtype tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingtype_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view trainingtype live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingtype_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update trainingtype temp')
            if MSID is None:
                print('MISID not found')
            form = TrainingTypeLiveUpdateForm(request.POST,)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('trainingtype_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TrainingTypeLiveUpdateForm(initial=master_type_live,)
            if master_type_temp and master_type_live:
                form = TrainingTypeLiveUpdateForm(initial=master_type_temp,)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TrainingType', 'trainingtype': 'active', 'trainingtype_show': 'show'
            }
            template_name = 'trainingtype_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingtype_view(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view trainingtype single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TrainingTypeLiveForm(initial=record)  

        if record:
            form = TrainingTypeLiveForm(initial=record,)
        else:
            form = TrainingTypeLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TrainingType', 'trainingtype': 'active', 'trainingtype_show': 'show'
        }
        template_name = 'trainingtype_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingtype_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TrainingType'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingtype_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingtype_list')
        

        MSID= get_service_plan('delete trainingtype')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TrainingType',
            "trainingtype_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('trainingtype_list')
        if workflow_authorize is True:
            return redirect('trainingtype_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingtype_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TrainingType')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingtype_list')
            
            form = TrainingTypeLiveForm(request.POST, inintial=record['TrainingType'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingType'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingtype_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'trainingtype_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingTypeTempPAForm(initial=record)
            form = TrainingTypeLiveForm(
                initial={**record['TrainingType'],},
                 # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingType',
            'data':record,
            "pa": True, 'trainingtype': 'active', 'trainingtype_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingtype_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def trainingtype_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TrainingType entry and move it to the live table.
    Retrieves the entry from TrainingTypeTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TrainingTypeLive
    and an optional history record is created in TrainingTypeHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TrainingType entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TrainingType'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingtype_list') 
            return redirect('trainingtype_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'trainingtype_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def goal_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view team')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            team_records = response['data']
        else:
            print('Data not found in response')
        form=GoalLiveForm(team_choice=team_records)
        
        if request.method == 'POST':
            form = GoalLiveForm(request.POST,files = request.FILES,team_choice=team_records)
            # temp_form = GoalTempForm(request.POST,files = request.FILES,team_choice=team_records)
            if form.is_valid() :
                MSID= get_service_plan('create goal')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['deadline'] is not None:                
                                    cleaned_data['deadline'] = cleaned_data['deadline'].strftime('%Y-%m-%d %H:%M:%S')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Goal', 'goal': 'active', 'goal_show': 'show'
        }
        template_name = 'goal_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goal_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view goal')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Goal', 'goal': 'active', 'goal_show': 'show'
        }
        template_name = 'goal_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goal_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa goal')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Goal',
            "goal_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view team')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            team_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Goal',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('goal_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Goal')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('goal_list')
            
            form = GoalLiveForm(request.POST, inintial=master_view['goal'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Goal'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Goal', 'goal': 'active', 'goal_show': 'show'
                }
                template_name = 'goal_create.html'
                return render(request, template_name, context)
        else:
            #form = GoalTempPAForm(initial=master_view['Goal'])
            form = GoalLiveForm(
                initial={**master_view['goal'],"team":master_view["goal"]["team"]	if	master_view["goal"]["team"]	else	None},
                team_choice=team_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Goal',
            "pa": True, 'goal': 'active', 'goal_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'goal_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goal_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view team')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            team_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Goal'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('goal_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('goal_list')
        

        MSID= get_service_plan('view goal tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "goal_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view goal live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "goal_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update goal temp')
            if MSID is None:
                print('MISID not found')
            form = GoalLiveUpdateForm(request.POST,team_choice=team_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['deadline'] is not None:                
                                    cleaned_data['deadline'] = cleaned_data['deadline'].strftime('%Y-%m-%d %H:%M:%S')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('goal_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = GoalLiveUpdateForm(initial=master_type_live,team_choice=team_records)
            if master_type_temp and master_type_live:
                form = GoalLiveUpdateForm(initial=master_type_temp,team_choice=team_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Goal', 'goal': 'active', 'goal_show': 'show'
            }
            template_name = 'goal_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goal_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view team')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            team_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view goal single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = GoalLiveForm(initial=record)  

        if record:
            form = GoalLiveForm(initial=record,team_choice=team_records)
        else:
            form = GoalLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Goal', 'goal': 'active', 'goal_show': 'show'
        }
        template_name = 'goal_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goal_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Goal'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('goal_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('goal_list')
        
       
        MSID = get_service_plan('view team')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            team_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete goal')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Goal',
            "goal_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('goal_list')
        if workflow_authorize is True:
            return redirect('goal_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Goal'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('goal_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Goal')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('goal_list')
            
            form = GoalLiveForm(request.POST, inintial=record['Goal'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Goal'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goal_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'goal_create.html'
                return render(request, template_name, context)
        else:
            #form = GoalTempPAForm(initial=record)
            form = GoalLiveForm(
                initial={**record['Goal'],},
                team_choice=team_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Goal',
            'data':record,
            "pa": True, 'goal': 'active', 'goal_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'goal_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def goal_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Goal entry and move it to the live table.
    Retrieves the entry from GoalTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to GoalLive
    and an optional history record is created in GoalHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Goal entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Goal'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('goal_list') 
            return redirect('goal_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'goal_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def jobposition_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        form=JobPositionLiveForm(department_choice=department_records)
        
        if request.method == 'POST':
            form = JobPositionLiveForm(request.POST,files = request.FILES,department_choice=department_records)
            # temp_form = JobPositionTempForm(request.POST,files = request.FILES,department_choice=department_records)
            if form.is_valid() :
                MSID= get_service_plan('create jobposition')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'JobPosition', 'jobposition': 'active', 'jobposition_show': 'show'
        }
        template_name = 'jobposition_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def jobposition_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view jobposition')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'JobPosition', 'jobposition': 'active', 'jobposition_show': 'show'
        }
        template_name = 'jobposition_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def jobposition_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa jobposition')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'JobPosition',
            "jobposition_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'JobPosition',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('jobposition_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data JobPosition')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('jobposition_list')
            
            form = JobPositionLiveForm(request.POST, inintial=master_view['jobposition'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'JobPosition'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'JobPosition', 'jobposition': 'active', 'jobposition_show': 'show'
                }
                template_name = 'jobposition_create.html'
                return render(request, template_name, context)
        else:
            #form = JobPositionTempPAForm(initial=master_view['JobPosition'])
            form = JobPositionLiveForm(
                initial={**master_view['jobposition'],"department":master_view["jobposition"]["department"]	if	master_view["jobposition"]["department"]	else	None},
                department_choice=department_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'JobPosition',
            "pa": True, 'jobposition': 'active', 'jobposition_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'jobposition_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def jobposition_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'JobPosition'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('jobposition_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('jobposition_list')
        

        MSID= get_service_plan('view jobposition tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "jobposition_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view jobposition live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "jobposition_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update jobposition temp')
            if MSID is None:
                print('MISID not found')
            form = JobPositionLiveUpdateForm(request.POST,department_choice=department_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('jobposition_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = JobPositionLiveUpdateForm(initial=master_type_live,department_choice=department_records)
            if master_type_temp and master_type_live:
                form = JobPositionLiveUpdateForm(initial=master_type_temp,department_choice=department_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'JobPosition', 'jobposition': 'active', 'jobposition_show': 'show'
            }
            template_name = 'jobposition_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def jobposition_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view jobposition single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = JobPositionLiveForm(initial=record)  

        if record:
            form = JobPositionLiveForm(initial=record,department_choice=department_records)
        else:
            form = JobPositionLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'JobPosition', 'jobposition': 'active', 'jobposition_show': 'show'
        }
        template_name = 'jobposition_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def jobposition_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'JobPosition'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('jobposition_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('jobposition_list')
        
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete jobposition')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'JobPosition',
            "jobposition_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('jobposition_list')
        if workflow_authorize is True:
            return redirect('jobposition_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'JobPosition'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('jobposition_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete JobPosition')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('jobposition_list')
            
            form = JobPositionLiveForm(request.POST, inintial=record['JobPosition'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'JobPosition'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('jobposition_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'jobposition_create.html'
                return render(request, template_name, context)
        else:
            #form = JobPositionTempPAForm(initial=record)
            form = JobPositionLiveForm(
                initial={**record['JobPosition'],},
                department_choice=department_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'JobPosition',
            'data':record,
            "pa": True, 'jobposition': 'active', 'jobposition_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'jobposition_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def jobposition_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing JobPosition entry and move it to the live table.
    Retrieves the entry from JobPositionTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to JobPositionLive
    and an optional history record is created in JobPositionHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the JobPosition entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'JobPosition'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('jobposition_list') 
            return redirect('jobposition_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'jobposition_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def staff_create(request):
    # try:
        token = request.session['user_token']

        MSID= get_service_plan('view leavetype')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        leave_record = response['data'][0]
        leave_record = [item for item in leave_record['obj'] if not item['is_deactivate']]
        print("+============+++++",leave_record)

        #------------Leave Type Record -----------#
       
        MSID = get_service_plan('role list')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            user_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view designation')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            designation_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        form=StaffLiveForm(user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
        
        if request.method == 'POST':
            form = StaffLiveForm(request.POST,files = request.FILES,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
            # temp_form = StaffTempForm(request.POST,files = request.FILES,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
            if form.is_valid() :
                MSID= get_service_plan('create staff')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['date_of_birth'] is not None:           
                                    cleaned_data['date_of_birth'] = cleaned_data['date_of_birth'].strftime('%Y-%m-%d')
                if cleaned_data['date_of_joining'] is not None:           
                                    cleaned_data['date_of_joining'] = cleaned_data['date_of_joining'].strftime('%Y-%m-%d')
                if cleaned_data['disable_date'] is not None:           
                                    cleaned_data['disable_date'] = cleaned_data['disable_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)
                print("+++++++==========",response)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    # return redirect('staff_list')
                if response['status_code'] ==  0:
                    # staff id
                    staff_id = response['data'][0]
                    print('staff_id',staff_id)
                    for data in leave_record:
                        leave_balance = request.POST.get(data['name'])
                        print('+++++++++++++++++++====>',leave_balance)
                        if leave_balance:
                            leave_form = {
                                'staff': staff_id,
                                'leave_type': data['code'],
                                'total_balance': leave_balance
                            }
                            MSID = get_service_plan('create leavebalance')
                            if MSID is None:
                                print('MISID not found') 
                            print('leave_form', leave_form)
                            data = {
                                'ms_id': MSID,
                                'ms_payload': leave_form
                            } 
                            print("data======",data)
                            json_data = json.dumps(data)
                            
                            response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
                            print('response========create=======', response)
                    
                    return redirect('staff_list')
                # else:
                #     messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Staff', 'staff': 'active', 'staff_show': 'show','leave_record':leave_record
        }
        template_name = 'staff_create.html'
        return render(request, template_name, context)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def staff_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view staff')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Staff', 'staff': 'active', 'staff_show': 'show'
        }
        template_name = 'staff_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staff_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa staff')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Staff',
            "staff_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            user_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view designation')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            designation_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Staff',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staff_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Staff')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staff_list')
            
            form = StaffLiveForm(request.POST, inintial=master_view['staff'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Staff'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Staff', 'staff': 'active', 'staff_show': 'show'
                }
                template_name = 'staff_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffTempPAForm(initial=master_view['Staff'])
            form = StaffLiveForm(
                initial={**master_view['staff'],"user":master_view["staff"]["user"]	if	master_view["staff"]["user"]	else	None,"designation":master_view["staff"]["designation"]	if	master_view["staff"]["designation"]	else	None,"department":master_view["staff"]["department"]	if	master_view["staff"]["department"]	else	None},
                user_choice=user_records,designation_choice=designation_records,department_choice=department_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Staff',
            "pa": True, 'staff': 'active', 'staff_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staff_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staff_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            user_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view designation')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            designation_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Staff'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staff_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staff_list')
        

        MSID= get_service_plan('view staff tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staff_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view staff live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staff_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update staff temp')
            if MSID is None:
                print('MISID not found')
            form = StaffLiveUpdateForm(request.POST,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['date_of_birth'] is not None:           
                                    cleaned_data['date_of_birth'] = cleaned_data['date_of_birth'].strftime('%Y-%m-%d')
                if cleaned_data['date_of_joining'] is not None:           
                                    cleaned_data['date_of_joining'] = cleaned_data['date_of_joining'].strftime('%Y-%m-%d')
                if cleaned_data['disable_date'] is not None:           
                                    cleaned_data['disable_date'] = cleaned_data['disable_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('staff_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = StaffLiveUpdateForm(initial=master_type_live,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
            if master_type_temp and master_type_live:
                form = StaffLiveUpdateForm(initial=master_type_temp,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Staff', 'staff': 'active', 'staff_show': 'show'
            }
            template_name = 'staff_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staff_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            user_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view designation')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            designation_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view staff single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = StaffLiveForm(initial=record)  

        if record:
            form = StaffLiveForm(initial=record,user_choice=user_records,designation_choice=designation_records,department_choice=department_records)
        else:
            form = StaffLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Staff', 'staff': 'active', 'staff_show': 'show'
        }
        template_name = 'staff_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staff_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Staff'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staff_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staff_list')
        
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            user_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view designation')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            designation_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view department')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            department_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete staff')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Staff',
            "staff_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('staff_list')
        if workflow_authorize is True:
            return redirect('staff_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Staff'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staff_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Staff')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staff_list')
            
            form = StaffLiveForm(request.POST, inintial=record['Staff'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Staff'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staff_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'staff_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffTempPAForm(initial=record)
            form = StaffLiveForm(
                initial={**record['Staff'],},
                user_choice=user_records,designation_choice=designation_records,department_choice=department_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Staff',
            'data':record,
            "pa": True, 'staff': 'active', 'staff_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staff_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def staff_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Staff entry and move it to the live table.
    Retrieves the entry from StaffTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to StaffLive
    and an optional history record is created in StaffHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Staff entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Staff'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('staff_list') 
            return redirect('staff_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'staff_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def trainingprogram_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingtype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_type_records = response['data']
        else:
            print('Data not found in response')
        form=TrainingProgramLiveForm(training_type_choice=training_type_records)
        
        if request.method == 'POST':
            form = TrainingProgramLiveForm(request.POST,files = request.FILES,training_type_choice=training_type_records)
            # temp_form = TrainingProgramTempForm(request.POST,files = request.FILES,training_type_choice=training_type_records)
            if form.is_valid() :
                MSID= get_service_plan('create trainingprogram')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'TrainingProgram', 'trainingprogram': 'active', 'trainingprogram_show': 'show'
        }
        template_name = 'trainingprogram_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingprogram_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view trainingprogram')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingProgram', 'trainingprogram': 'active', 'trainingprogram_show': 'show'
        }
        template_name = 'trainingprogram_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingprogram_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa trainingprogram')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TrainingProgram',
            "trainingprogram_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view trainingtype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_type_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingProgram',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingprogram_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TrainingProgram')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingprogram_list')
            
            form = TrainingProgramLiveForm(request.POST, inintial=master_view['trainingprogram'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingProgram'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TrainingProgram', 'trainingprogram': 'active', 'trainingprogram_show': 'show'
                }
                template_name = 'trainingprogram_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingProgramTempPAForm(initial=master_view['TrainingProgram'])
            form = TrainingProgramLiveForm(
                initial={**master_view['trainingprogram'],"training_type":master_view["trainingprogram"]["training_type"]	if	master_view["trainingprogram"]["training_type"]	else	None},
                training_type_choice=training_type_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingProgram',
            "pa": True, 'trainingprogram': 'active', 'trainingprogram_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingprogram_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingprogram_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingtype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TrainingProgram'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingprogram_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingprogram_list')
        

        MSID= get_service_plan('view trainingprogram tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingprogram_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view trainingprogram live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingprogram_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update trainingprogram temp')
            if MSID is None:
                print('MISID not found')
            form = TrainingProgramLiveUpdateForm(request.POST,training_type_choice=training_type_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('trainingprogram_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TrainingProgramLiveUpdateForm(initial=master_type_live,training_type_choice=training_type_records)
            if master_type_temp and master_type_live:
                form = TrainingProgramLiveUpdateForm(initial=master_type_temp,training_type_choice=training_type_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TrainingProgram', 'trainingprogram': 'active', 'trainingprogram_show': 'show'
            }
            template_name = 'trainingprogram_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingprogram_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingtype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view trainingprogram single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TrainingProgramLiveForm(initial=record)  

        if record:
            form = TrainingProgramLiveForm(initial=record,training_type_choice=training_type_records)
        else:
            form = TrainingProgramLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TrainingProgram', 'trainingprogram': 'active', 'trainingprogram_show': 'show'
        }
        template_name = 'trainingprogram_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingprogram_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TrainingProgram'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingprogram_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingprogram_list')
        
       
        MSID = get_service_plan('view trainingtype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_type_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete trainingprogram')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TrainingProgram',
            "trainingprogram_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('trainingprogram_list')
        if workflow_authorize is True:
            return redirect('trainingprogram_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingProgram'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingprogram_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TrainingProgram')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingprogram_list')
            
            form = TrainingProgramLiveForm(request.POST, inintial=record['TrainingProgram'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingProgram'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingprogram_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'trainingprogram_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingProgramTempPAForm(initial=record)
            form = TrainingProgramLiveForm(
                initial={**record['TrainingProgram'],},
                training_type_choice=training_type_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingProgram',
            'data':record,
            "pa": True, 'trainingprogram': 'active', 'trainingprogram_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingprogram_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def trainingprogram_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TrainingProgram entry and move it to the live table.
    Retrieves the entry from TrainingProgramTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TrainingProgramLive
    and an optional history record is created in TrainingProgramHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TrainingProgram entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TrainingProgram'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingprogram_list') 
            return redirect('trainingprogram_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'trainingprogram_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def goalprogress_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        form=GoalProgressLiveForm(goal_choice=goal_records)
        
        if request.method == 'POST':
            form = GoalProgressLiveForm(request.POST,files = request.FILES,goal_choice=goal_records)
            # temp_form = GoalProgressTempForm(request.POST,files = request.FILES,goal_choice=goal_records)
            if form.is_valid() :
                MSID= get_service_plan('create goalprogress')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['progress_date'] is not None:           
                                    cleaned_data['progress_date'] = cleaned_data['progress_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'GoalProgress', 'goalprogress': 'active', 'goalprogress_show': 'show'
        }
        template_name = 'goalprogress_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goalprogress_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view goalprogress')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'GoalProgress', 'goalprogress': 'active', 'goalprogress_show': 'show'
        }
        template_name = 'goalprogress_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goalprogress_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa goalprogress')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'GoalProgress',
            "goalprogress_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'GoalProgress',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('goalprogress_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data GoalProgress')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('goalprogress_list')
            
            form = GoalProgressLiveForm(request.POST, inintial=master_view['goalprogress'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'GoalProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'GoalProgress', 'goalprogress': 'active', 'goalprogress_show': 'show'
                }
                template_name = 'goalprogress_create.html'
                return render(request, template_name, context)
        else:
            #form = GoalProgressTempPAForm(initial=master_view['GoalProgress'])
            form = GoalProgressLiveForm(
                initial={**master_view['goalprogress'],"goal":master_view["goalprogress"]["goal"]	if	master_view["goalprogress"]["goal"]	else	None},
                goal_choice=goal_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'GoalProgress',
            "pa": True, 'goalprogress': 'active', 'goalprogress_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'goalprogress_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goalprogress_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'GoalProgress'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('goalprogress_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('goalprogress_list')
        

        MSID= get_service_plan('view goalprogress tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "goalprogress_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view goalprogress live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "goalprogress_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update goalprogress temp')
            if MSID is None:
                print('MISID not found')
            form = GoalProgressLiveUpdateForm(request.POST,goal_choice=goal_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['progress_date'] is not None:           
                                    cleaned_data['progress_date'] = cleaned_data['progress_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('goalprogress_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = GoalProgressLiveUpdateForm(initial=master_type_live,goal_choice=goal_records)
            if master_type_temp and master_type_live:
                form = GoalProgressLiveUpdateForm(initial=master_type_temp,goal_choice=goal_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'GoalProgress', 'goalprogress': 'active', 'goalprogress_show': 'show'
            }
            template_name = 'goalprogress_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goalprogress_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view goalprogress single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = GoalProgressLiveForm(initial=record)  

        if record:
            form = GoalProgressLiveForm(initial=record,goal_choice=goal_records)
        else:
            form = GoalProgressLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'GoalProgress', 'goalprogress': 'active', 'goalprogress_show': 'show'
        }
        template_name = 'goalprogress_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def goalprogress_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'GoalProgress'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('goalprogress_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('goalprogress_list')
        
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete goalprogress')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'GoalProgress',
            "goalprogress_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('goalprogress_list')
        if workflow_authorize is True:
            return redirect('goalprogress_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'GoalProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('goalprogress_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete GoalProgress')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('goalprogress_list')
            
            form = GoalProgressLiveForm(request.POST, inintial=record['GoalProgress'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'GoalProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('goalprogress_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'goalprogress_create.html'
                return render(request, template_name, context)
        else:
            #form = GoalProgressTempPAForm(initial=record)
            form = GoalProgressLiveForm(
                initial={**record['GoalProgress'],},
                goal_choice=goal_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'GoalProgress',
            'data':record,
            "pa": True, 'goalprogress': 'active', 'goalprogress_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'goalprogress_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def goalprogress_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing GoalProgress entry and move it to the live table.
    Retrieves the entry from GoalProgressTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to GoalProgressLive
    and an optional history record is created in GoalProgressHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the GoalProgress entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'GoalProgress'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('goalprogress_list') 
            return redirect('goalprogress_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'goalprogress_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def task_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            assigned_to_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        form=TaskLiveForm(assigned_to_choice=assigned_to_records,goal_choice=goal_records)
        
        if request.method == 'POST':
            form = TaskLiveForm(request.POST,files = request.FILES,assigned_to_choice=assigned_to_records,goal_choice=goal_records)
            # temp_form = TaskTempForm(request.POST,files = request.FILES,assigned_to_choice=assigned_to_records,goal_choice=goal_records)
            if form.is_valid() :
                MSID= get_service_plan('create task')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['deadline'] is not None:                
                                    cleaned_data['deadline'] = cleaned_data['deadline'].strftime('%Y-%m-%d %H:%M:%S')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('task_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Task', 'task': 'active', 'task_show': 'show'
        }
        template_name = 'task_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def task_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view task')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Task', 'task': 'active', 'task_show': 'show'
        }
        template_name = 'task_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def task_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa task')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Task',
            "task_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            assigned_to_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Task',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('task_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('task_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Task')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('task_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('task_list')
            
            form = TaskLiveForm(request.POST, inintial=master_view['task'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Task'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('task_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Task', 'task': 'active', 'task_show': 'show'
                }
                template_name = 'task_create.html'
                return render(request, template_name, context)
        else:
            #form = TaskTempPAForm(initial=master_view['Task'])
            form = TaskLiveForm(
                initial={**master_view['task'],"assigned_to":master_view["task"]["assigned_to"]	if	master_view["task"]["assigned_to"]	else	None,"goal":master_view["task"]["goal"]	if	master_view["task"]["goal"]	else	None},
                assigned_to_choice=assigned_to_records,goal_choice=goal_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Task',
            "pa": True, 'task': 'active', 'task_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'task_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def task_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            assigned_to_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Task'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('task_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('task_list')
        

        MSID= get_service_plan('view task tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "task_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view task live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "task_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update task temp')
            if MSID is None:
                print('MISID not found')
            form = TaskLiveUpdateForm(request.POST,assigned_to_choice=assigned_to_records,goal_choice=goal_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['deadline'] is not None:                
                                    cleaned_data['deadline'] = cleaned_data['deadline'].strftime('%Y-%m-%d %H:%M:%S')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('task_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TaskLiveUpdateForm(initial=master_type_live,assigned_to_choice=assigned_to_records,goal_choice=goal_records)
            if master_type_temp and master_type_live:
                form = TaskLiveUpdateForm(initial=master_type_temp,assigned_to_choice=assigned_to_records,goal_choice=goal_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Task', 'task': 'active', 'task_show': 'show'
            }
            template_name = 'task_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def task_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            assigned_to_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view task single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TaskLiveForm(initial=record)  

        if record:
            form = TaskLiveForm(initial=record,assigned_to_choice=assigned_to_records,goal_choice=goal_records)
        else:
            form = TaskLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Task', 'task': 'active', 'task_show': 'show'
        }
        template_name = 'task_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def task_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Task'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('task_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('task_list')
        
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            assigned_to_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view goal')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            goal_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete task')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Task',
            "task_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('task_list')
        if workflow_authorize is True:
            return redirect('task_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Task'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('task_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('task_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Task')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('task_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('task_list')
            
            form = TaskLiveForm(request.POST, inintial=record['Task'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Task'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('task_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'task_create.html'
                return render(request, template_name, context)
        else:
            #form = TaskTempPAForm(initial=record)
            form = TaskLiveForm(
                initial={**record['Task'],},
                assigned_to_choice=assigned_to_records,goal_choice=goal_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Task',
            'data':record,
            "pa": True, 'task': 'active', 'task_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'task_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def task_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Task entry and move it to the live table.
    Retrieves the entry from TaskTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TaskLive
    and an optional history record is created in TaskHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Task entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Task'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('task_list') 
            return redirect('task_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'task_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def candidate_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view jobposition')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            applied_position_records = response['data']
        else:
            print('Data not found in response')
        form=CandidateLiveForm(applied_position_choice=applied_position_records)
        
        if request.method == 'POST':
            form = CandidateLiveForm(request.POST,files = request.FILES,applied_position_choice=applied_position_records)
            # temp_form = CandidateTempForm(request.POST,files = request.FILES,applied_position_choice=applied_position_records)
            if form.is_valid() :
                MSID= get_service_plan('create candidate')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['applied_date'] is not None:           
                                    cleaned_data['applied_date'] = cleaned_data['applied_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Candidate', 'candidate': 'active', 'candidate_show': 'show'
        }
        template_name = 'candidate_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def candidate_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view candidate')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Candidate', 'candidate': 'active', 'candidate_show': 'show'
        }
        template_name = 'candidate_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def candidate_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa candidate')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Candidate',
            "candidate_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view jobposition')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            applied_position_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Candidate',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('candidate_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Candidate')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('candidate_list')
            
            form = CandidateLiveForm(request.POST, inintial=master_view['candidate'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Candidate'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Candidate', 'candidate': 'active', 'candidate_show': 'show'
                }
                template_name = 'candidate_create.html'
                return render(request, template_name, context)
        else:
            #form = CandidateTempPAForm(initial=master_view['Candidate'])
            form = CandidateLiveForm(
                initial={**master_view['candidate'],"applied_position":master_view["candidate"]["applied_position"]	if	master_view["candidate"]["applied_position"]	else	None},
                applied_position_choice=applied_position_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Candidate',
            "pa": True, 'candidate': 'active', 'candidate_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'candidate_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def candidate_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view jobposition')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            applied_position_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Candidate'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('candidate_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('candidate_list')
        

        MSID= get_service_plan('view candidate tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "candidate_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view candidate live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "candidate_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update candidate temp')
            if MSID is None:
                print('MISID not found')
            form = CandidateLiveUpdateForm(request.POST,applied_position_choice=applied_position_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['applied_date'] is not None:           
                                    cleaned_data['applied_date'] = cleaned_data['applied_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('candidate_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = CandidateLiveUpdateForm(initial=master_type_live,applied_position_choice=applied_position_records)
            if master_type_temp and master_type_live:
                form = CandidateLiveUpdateForm(initial=master_type_temp,applied_position_choice=applied_position_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Candidate', 'candidate': 'active', 'candidate_show': 'show'
            }
            template_name = 'candidate_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def candidate_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view jobposition')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            applied_position_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view candidate single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = CandidateLiveForm(initial=record)  

        if record:
            form = CandidateLiveForm(initial=record,applied_position_choice=applied_position_records)
        else:
            form = CandidateLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Candidate', 'candidate': 'active', 'candidate_show': 'show'
        }
        template_name = 'candidate_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def candidate_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Candidate'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('candidate_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('candidate_list')
        
       
        MSID = get_service_plan('view jobposition')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            applied_position_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete candidate')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Candidate',
            "candidate_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('candidate_list')
        if workflow_authorize is True:
            return redirect('candidate_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Candidate'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('candidate_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Candidate')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('candidate_list')
            
            form = CandidateLiveForm(request.POST, inintial=record['Candidate'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Candidate'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('candidate_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'candidate_create.html'
                return render(request, template_name, context)
        else:
            #form = CandidateTempPAForm(initial=record)
            form = CandidateLiveForm(
                initial={**record['Candidate'],},
                applied_position_choice=applied_position_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Candidate',
            'data':record,
            "pa": True, 'candidate': 'active', 'candidate_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'candidate_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def candidate_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Candidate entry and move it to the live table.
    Retrieves the entry from CandidateTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to CandidateLive
    and an optional history record is created in CandidateHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Candidate entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Candidate'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('candidate_list') 
            return redirect('candidate_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'candidate_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def attendancerecord_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=AttendanceRecordLiveForm(staff_choice=staff_records)
        
        if request.method == 'POST':
            form = AttendanceRecordLiveForm(request.POST,files = request.FILES,staff_choice=staff_records)
            # temp_form = AttendanceRecordTempForm(request.POST,files = request.FILES,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create attendancerecord')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['date'] is not None:           
                                    cleaned_data['date'] = cleaned_data['date'].strftime('%Y-%m-%d')
                if cleaned_data['check_in_time'] is not None:                
                                    cleaned_data['check_in_time'] = cleaned_data['check_in_time'].strftime('%H:%M:%S')
                if cleaned_data['check_out_time'] is not None:                
                                    cleaned_data['check_out_time'] = cleaned_data['check_out_time'].strftime('%H:%M:%S')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'AttendanceRecord', 'attendancerecord': 'active', 'attendancerecord_show': 'show'
        }
        template_name = 'attendancerecord_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancerecord_list(request):
    try:
        token = request.session['user_token']
        
        MSID = get_service_plan('get staff')
        if MSID is None:
            print('MISID not found')
        payload_form = {
          
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        records = response['data']
        print("test66666",records)


        MSID= get_service_plan('view attendancerecord')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': records,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'AttendanceRecord', 'attendancerecord': 'active', 'attendancerecord_show': 'show'
        }
        template_name = 'attendancerecord_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancerecord_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa attendancerecord')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'AttendanceRecord',
            "attendancerecord_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for save attendance record')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceRecord',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('attendancerecord_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data AttendanceRecord')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('attendancerecord_list')
            
            form = AttendanceRecordLiveForm(request.POST, inintial=master_view['attendancerecord'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceRecord'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'AttendanceRecord', 'attendancerecord': 'active', 'attendancerecord_show': 'show'
                }
                template_name = 'attendancerecord_create.html'
                return render(request, template_name, context)
        else:
            #form = AttendanceRecordTempPAForm(initial=master_view['AttendanceRecord'])
            form = AttendanceRecordLiveForm(
                initial={**master_view['attendancerecord'],"staff":master_view["attendancerecord"]["staff"]	if	master_view["attendancerecord"]["staff"]	else	None},
                staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'AttendanceRecord',
            "pa": True, 'attendancerecord': 'active', 'attendancerecord_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'attendancerecord_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancerecord_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'AttendanceRecord'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('attendancerecord_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('attendancerecord_list')
        

        MSID= get_service_plan('view attendancerecord tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "attendancerecord_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view attendancerecord live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "attendancerecord_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update attendancerecord temp')
            if MSID is None:
                print('MISID not found')
            form = AttendanceRecordLiveUpdateForm(request.POST,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['date'] is not None:           
                                    cleaned_data['date'] = cleaned_data['date'].strftime('%Y-%m-%d')
                if cleaned_data['check_in_time'] is not None:                
                                    cleaned_data['check_in_time'] = cleaned_data['check_in_time'].strftime('%H:%M:%S')
                if cleaned_data['check_out_time'] is not None:                
                                    cleaned_data['check_out_time'] = cleaned_data['check_out_time'].strftime('%H:%M:%S')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('attendancerecord_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = AttendanceRecordLiveUpdateForm(initial=master_type_live,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = AttendanceRecordLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'AttendanceRecord', 'attendancerecord': 'active', 'attendancerecord_show': 'show'
            }
            template_name = 'attendancerecord_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancerecord_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view attendancerecord single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = AttendanceRecordLiveForm(initial=record)  

        if record:
            form = AttendanceRecordLiveForm(initial=record,staff_choice=staff_records)
        else:
            form = AttendanceRecordLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'AttendanceRecord', 'attendancerecord': 'active', 'attendancerecord_show': 'show'
        }
        template_name = 'attendancerecord_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})



@custom_login_required
def attendancerecord_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'AttendanceRecord'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('attendancerecord_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('attendancerecord_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete attendancerecord')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'AttendanceRecord',
            "attendancerecord_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('attendancerecord_list')
        if workflow_authorize is True:
            return redirect('attendancerecord_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceRecord'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('attendancerecord_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete AttendanceRecord')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('attendancerecord_list')
            
            form = AttendanceRecordLiveForm(request.POST, inintial=record['AttendanceRecord'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceRecord'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancerecord_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'attendancerecord_create.html'
                return render(request, template_name, context)
        else:
            #form = AttendanceRecordTempPAForm(initial=record)
            form = AttendanceRecordLiveForm(
                initial={**record['AttendanceRecord'],},
                staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'AttendanceRecord',
            'data':record,
            "pa": True, 'attendancerecord': 'active', 'attendancerecord_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'attendancerecord_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

      
@custom_login_required
def attendancerecord_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing AttendanceRecord entry and move it to the live table.
    Retrieves the entry from AttendanceRecordTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to AttendanceRecordLive
    and an optional history record is created in AttendanceRecordHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the AttendanceRecord entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('save attendancerecord when work flow')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'AttendanceRecord'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('attendancerecord_list') 
            return redirect('attendancerecord_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'attendancerecord_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def attendancesummary_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=AttendanceSummaryLiveForm(staff_choice=staff_records)
        
        if request.method == 'POST':
            form = AttendanceSummaryLiveForm(request.POST,files = request.FILES,staff_choice=staff_records)
            # temp_form = AttendanceSummaryTempForm(request.POST,files = request.FILES,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create attendancesummary')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'AttendanceSummary', 'attendancesummary': 'active', 'attendancesummary_show': 'show'
        }
        template_name = 'attendancesummary_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})



@custom_login_required
def attendancesummary_list(request):
    # try:

        token = request.session['user_token']
        
        if request.method== "POST":
              
            month = request.POST.get('month')
            print("Month=====",month)
            year = request.POST.get('year')
            print("year====", year)
            

            MSID= get_service_plan('view attendancesummary')
            if MSID is None:
                print('MISID not found')
            payload_form = {   
                    'month':month,   
                    'year':year 
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            record = response['data'][0]

            obj=record['obj']
            # obj_pa=record['obj_pa']
            # obj_wait_auth=record['auth_request']
    
            # work_flow=record['work_flow']
            # pa_count=len(obj_pa)
            # auth_count=len(obj_wait_auth)
            # total_count = pa_count + auth_count
            # self_authorize=[]
            # for data in work_flow:
            #     self_authorize.append(data['self_authorized'])

            # if all(self_authorize):
            #     self_authorized=True
            # else:
            #     self_authorized=False
            
            # print('self_authorized',self_authorized)

            context = {
                'obj': obj,
                # 'app_name':APP_NAME,
                # 'obj_pa': obj_pa if obj_pa else None,
                # 'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
                # 'work_flow':work_flow if work_flow else None,
                # 'self_authorized':self_authorized,
                # 'pa_count':pa_count,
                # 'auth_count':auth_count,
                # 'total_count':total_count,
                "screen_name": 'AttendanceSummary', 'attendancesummary': 'active', 'attendancesummary_show': 'show'
            }
            template_name = 'attendancesummary_list.html'
            return render(request, template_name, context)
        template_name = 'attendancesummary_list.html'
        return render(request, template_name)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def attendancesummary_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa attendancesummary')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'AttendanceSummary',
            "attendancesummary_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceSummary',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('attendancesummary_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data AttendanceSummary')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('attendancesummary_list')
            
            form = AttendanceSummaryLiveForm(request.POST, inintial=master_view['attendancesummary'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceSummary'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'AttendanceSummary', 'attendancesummary': 'active', 'attendancesummary_show': 'show'
                }
                template_name = 'attendancesummary_create.html'
                return render(request, template_name, context)
        else:
            #form = AttendanceSummaryTempPAForm(initial=master_view['AttendanceSummary'])
            form = AttendanceSummaryLiveForm(
                initial={**master_view['attendancesummary'],"staff":master_view["attendancesummary"]["staff"]	if	master_view["attendancesummary"]["staff"]	else	None},
                staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'AttendanceSummary',
            "pa": True, 'attendancesummary': 'active', 'attendancesummary_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'attendancesummary_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancesummary_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'AttendanceSummary'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('attendancesummary_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('attendancesummary_list')
        

        MSID= get_service_plan('view attendancesummary tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "attendancesummary_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view attendancesummary live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "attendancesummary_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update attendancesummary temp')
            if MSID is None:
                print('MISID not found')
            form = AttendanceSummaryLiveUpdateForm(request.POST,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('attendancesummary_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = AttendanceSummaryLiveUpdateForm(initial=master_type_live,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = AttendanceSummaryLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'AttendanceSummary', 'attendancesummary': 'active', 'attendancesummary_show': 'show'
            }
            template_name = 'attendancesummary_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def attendancesummary_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view attendancesummary single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = AttendanceSummaryLiveForm(initial=record)  

        if record:
            form = AttendanceSummaryLiveForm(initial=record,staff_choice=staff_records)
        else:
            form = AttendanceSummaryLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'AttendanceSummary', 'attendancesummary': 'active', 'attendancesummary_show': 'show'
        }
        template_name = 'attendancesummary_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def attendancesummary_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'AttendanceSummary'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('attendancesummary_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('attendancesummary_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete attendancesummary')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'AttendanceSummary',
            "attendancesummary_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('attendancesummary_list')
        if workflow_authorize is True:
            return redirect('attendancesummary_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceSummary'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('attendancesummary_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete AttendanceSummary')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('attendancesummary_list')
            
            form = AttendanceSummaryLiveForm(request.POST, inintial=record['AttendanceSummary'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'AttendanceSummary'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('attendancesummary_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'attendancesummary_create.html'
                return render(request, template_name, context)
        else:
            #form = AttendanceSummaryTempPAForm(initial=record)
            form = AttendanceSummaryLiveForm(
                initial={**record['AttendanceSummary'],},
                staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'AttendanceSummary',
            'data':record,
            "pa": True, 'attendancesummary': 'active', 'attendancesummary_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'attendancesummary_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

          
@custom_login_required
def attendancesummary_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing AttendanceSummary entry and move it to the live table.
    Retrieves the entry from AttendanceSummaryTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to AttendanceSummaryLive
    and an optional history record is created in AttendanceSummaryHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the AttendanceSummary entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'AttendanceSummary'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('attendancesummary_list') 
            return redirect('attendancesummary_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'attendancesummary_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def benefit_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=BenefitLiveForm(staff_choice=staff_records)
        
        if request.method == 'POST':
            form = BenefitLiveForm(request.POST,files = request.FILES,staff_choice=staff_records)
            # temp_form = BenefitTempForm(request.POST,files = request.FILES,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create benefit')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Benefit', 'benefit': 'active', 'benefit_show': 'show'
        }
        template_name = 'benefit_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def benefit_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view benefit')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Benefit', 'benefit': 'active', 'benefit_show': 'show'
        }
        template_name = 'benefit_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def benefit_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa benefit')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Benefit',
            "benefit_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Benefit',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('benefit_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Benefit')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('benefit_list')
            
            form = BenefitLiveForm(request.POST, inintial=master_view['benefit'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Benefit'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Benefit', 'benefit': 'active', 'benefit_show': 'show'
                }
                template_name = 'benefit_create.html'
                return render(request, template_name, context)
        else:
            #form = BenefitTempPAForm(initial=master_view['Benefit'])
            form = BenefitLiveForm(
                initial={**master_view['benefit'],"staff":master_view["benefit"]["staff"]	if	master_view["benefit"]["staff"]	else	None},
                staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Benefit',
            "pa": True, 'benefit': 'active', 'benefit_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'benefit_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def benefit_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Benefit'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('benefit_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('benefit_list')
        

        MSID= get_service_plan('view benefit tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "benefit_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view benefit live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "benefit_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update benefit temp')
            if MSID is None:
                print('MISID not found')
            form = BenefitLiveUpdateForm(request.POST,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('benefit_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = BenefitLiveUpdateForm(initial=master_type_live,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = BenefitLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Benefit', 'benefit': 'active', 'benefit_show': 'show'
            }
            template_name = 'benefit_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def benefit_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view benefit single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = BenefitLiveForm(initial=record)  

        if record:
            form = BenefitLiveForm(initial=record,staff_choice=staff_records)
        else:
            form = BenefitLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Benefit', 'benefit': 'active', 'benefit_show': 'show'
        }
        template_name = 'benefit_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def benefit_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Benefit'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('benefit_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('benefit_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete benefit')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Benefit',
            "benefit_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('benefit_list')
        if workflow_authorize is True:
            return redirect('benefit_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Benefit'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('benefit_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Benefit')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('benefit_list')
            
            form = BenefitLiveForm(request.POST, inintial=record['Benefit'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Benefit'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('benefit_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'benefit_create.html'
                return render(request, template_name, context)
        else:
            #form = BenefitTempPAForm(initial=record)
            form = BenefitLiveForm(
                initial={**record['Benefit'],},
                staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Benefit',
            'data':record,
            "pa": True, 'benefit': 'active', 'benefit_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'benefit_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def benefit_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Benefit entry and move it to the live table.
    Retrieves the entry from BenefitTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to BenefitLive
    and an optional history record is created in BenefitHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Benefit entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Benefit'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('benefit_list') 
            return redirect('benefit_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'benefit_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def compensation_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=CompensationLiveForm(staff_choice=staff_records)
        
        if request.method == 'POST':
            form = CompensationLiveForm(request.POST,files = request.FILES,staff_choice=staff_records)
            # temp_form = CompensationTempForm(request.POST,files = request.FILES,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create compensation')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Compensation', 'compensation': 'active', 'compensation_show': 'show'
        }
        template_name = 'compensation_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def compensation_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view compensation')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Compensation', 'compensation': 'active', 'compensation_show': 'show'
        }
        template_name = 'compensation_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def compensation_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa compensation')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Compensation',
            "compensation_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Compensation',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('compensation_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Compensation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('compensation_list')
            
            form = CompensationLiveForm(request.POST, inintial=master_view['compensation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Compensation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Compensation', 'compensation': 'active', 'compensation_show': 'show'
                }
                template_name = 'compensation_create.html'
                return render(request, template_name, context)
        else:
            #form = CompensationTempPAForm(initial=master_view['Compensation'])
            form = CompensationLiveForm(
                initial={**master_view['compensation'],"staff":master_view["compensation"]["staff"]	if	master_view["compensation"]["staff"]	else	None},
                staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Compensation',
            "pa": True, 'compensation': 'active', 'compensation_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'compensation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def compensation_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Compensation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('compensation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('compensation_list')
        

        MSID= get_service_plan('view compensation tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "compensation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view compensation live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "compensation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update compensation temp')
            if MSID is None:
                print('MISID not found')
            form = CompensationLiveUpdateForm(request.POST,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('compensation_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = CompensationLiveUpdateForm(initial=master_type_live,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = CompensationLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Compensation', 'compensation': 'active', 'compensation_show': 'show'
            }
            template_name = 'compensation_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def compensation_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view compensation single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = CompensationLiveForm(initial=record)  

        if record:
            form = CompensationLiveForm(initial=record,staff_choice=staff_records)
        else:
            form = CompensationLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Compensation', 'compensation': 'active', 'compensation_show': 'show'
        }
        template_name = 'compensation_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def compensation_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Compensation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('compensation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('compensation_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete compensation')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Compensation',
            "compensation_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('compensation_list')
        if workflow_authorize is True:
            return redirect('compensation_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Compensation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('compensation_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Compensation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('compensation_list')
            
            form = CompensationLiveForm(request.POST, inintial=record['Compensation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Compensation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('compensation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'compensation_create.html'
                return render(request, template_name, context)
        else:
            #form = CompensationTempPAForm(initial=record)
            form = CompensationLiveForm(
                initial={**record['Compensation'],},
                staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Compensation',
            'data':record,
            "pa": True, 'compensation': 'active', 'compensation_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'compensation_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def compensation_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Compensation entry and move it to the live table.
    Retrieves the entry from CompensationTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to CompensationLive
    and an optional history record is created in CompensationHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Compensation entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Compensation'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('compensation_list') 
            return redirect('compensation_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'compensation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def deduction_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=DeductionLiveForm(staff_choice=staff_records)
        
        if request.method == 'POST':
            form = DeductionLiveForm(request.POST,files = request.FILES,staff_choice=staff_records)
            # temp_form = DeductionTempForm(request.POST,files = request.FILES,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create deduction')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Deduction', 'deduction': 'active', 'deduction_show': 'show'
        }
        template_name = 'deduction_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def deduction_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view deduction')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Deduction', 'deduction': 'active', 'deduction_show': 'show'
        }
        template_name = 'deduction_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def deduction_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa deduction')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Deduction',
            "deduction_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Deduction',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('deduction_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Deduction')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('deduction_list')
            
            form = DeductionLiveForm(request.POST, inintial=master_view['deduction'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Deduction'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Deduction', 'deduction': 'active', 'deduction_show': 'show'
                }
                template_name = 'deduction_create.html'
                return render(request, template_name, context)
        else:
            #form = DeductionTempPAForm(initial=master_view['Deduction'])
            form = DeductionLiveForm(
                initial={**master_view['deduction'],"staff":master_view["deduction"]["staff"]	if	master_view["deduction"]["staff"]	else	None},
                staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Deduction',
            "pa": True, 'deduction': 'active', 'deduction_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'deduction_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def deduction_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Deduction'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('deduction_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('deduction_list')
        

        MSID= get_service_plan('view deduction tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "deduction_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view deduction live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "deduction_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update deduction temp')
            if MSID is None:
                print('MISID not found')
            form = DeductionLiveUpdateForm(request.POST,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('deduction_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = DeductionLiveUpdateForm(initial=master_type_live,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = DeductionLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Deduction', 'deduction': 'active', 'deduction_show': 'show'
            }
            template_name = 'deduction_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def deduction_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view deduction single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = DeductionLiveForm(initial=record)  

        if record:
            form = DeductionLiveForm(initial=record,staff_choice=staff_records)
        else:
            form = DeductionLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Deduction', 'deduction': 'active', 'deduction_show': 'show'
        }
        template_name = 'deduction_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def deduction_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Deduction'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('deduction_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('deduction_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete deduction')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Deduction',
            "deduction_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('deduction_list')
        if workflow_authorize is True:
            return redirect('deduction_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Deduction'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('deduction_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Deduction')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('deduction_list')
            
            form = DeductionLiveForm(request.POST, inintial=record['Deduction'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Deduction'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('deduction_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'deduction_create.html'
                return render(request, template_name, context)
        else:
            #form = DeductionTempPAForm(initial=record)
            form = DeductionLiveForm(
                initial={**record['Deduction'],},
                staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Deduction',
            'data':record,
            "pa": True, 'deduction': 'active', 'deduction_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'deduction_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def deduction_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Deduction entry and move it to the live table.
    Retrieves the entry from DeductionTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to DeductionLive
    and an optional history record is created in DeductionHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Deduction entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Deduction'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('deduction_list') 
            return redirect('deduction_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'deduction_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def leavebalance_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')
        form=LeaveBalanceLiveForm(staff_choice=staff_records,leave_type_choice=leave_type_records)
        
        if request.method == 'POST':
            form = LeaveBalanceLiveForm(request.POST,files = request.FILES,staff_choice=staff_records,leave_type_choice=leave_type_records)
            # temp_form = LeaveBalanceTempForm(request.POST,files = request.FILES,staff_choice=staff_records,leave_type_choice=leave_type_records)
            if form.is_valid() :
                MSID= get_service_plan('create leavebalance')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'LeaveBalance', 'leavebalance': 'active', 'leavebalance_show': 'show'
        }
        template_name = 'leavebalance_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavebalance_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view leavebalance')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'LeaveBalance', 'leavebalance': 'active', 'leavebalance_show': 'show'
        }
        template_name = 'leavebalance_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavebalance_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa leavebalance')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'LeaveBalance',
            "leavebalance_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveBalance',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leavebalance_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data LeaveBalance')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leavebalance_list')
            
            form = LeaveBalanceLiveForm(request.POST, inintial=master_view['leavebalance'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveBalance'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'LeaveBalance', 'leavebalance': 'active', 'leavebalance_show': 'show'
                }
                template_name = 'leavebalance_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveBalanceTempPAForm(initial=master_view['LeaveBalance'])
            form = LeaveBalanceLiveForm(
                initial={**master_view['leavebalance'],"staff":master_view["leavebalance"]["staff"]	if	master_view["leavebalance"]["staff"]	else	None,"leave_type":master_view["leavebalance"]["leave_type"]	if	master_view["leavebalance"]["leave_type"]	else	None},
                staff_choice=staff_records,leave_type_choice=leave_type_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveBalance',
            "pa": True, 'leavebalance': 'active', 'leavebalance_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leavebalance_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavebalance_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'LeaveBalance'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leavebalance_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leavebalance_list')
        

        MSID= get_service_plan('view leavebalance tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leavebalance_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view leavebalance live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leavebalance_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update leavebalance temp')
            if MSID is None:
                print('MISID not found')
            form = LeaveBalanceLiveUpdateForm(request.POST,staff_choice=staff_records,leave_type_choice=leave_type_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('leavebalance_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = LeaveBalanceLiveUpdateForm(initial=master_type_live,staff_choice=staff_records,leave_type_choice=leave_type_records)
            if master_type_temp and master_type_live:
                form = LeaveBalanceLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records,leave_type_choice=leave_type_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'LeaveBalance', 'leavebalance': 'active', 'leavebalance_show': 'show'
            }
            template_name = 'leavebalance_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavebalance_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view leavebalance single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = LeaveBalanceLiveForm(initial=record)  

        if record:
            form = LeaveBalanceLiveForm(initial=record,staff_choice=staff_records,leave_type_choice=leave_type_records)
        else:
            form = LeaveBalanceLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'LeaveBalance', 'leavebalance': 'active', 'leavebalance_show': 'show'
        }
        template_name = 'leavebalance_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leavebalance_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'LeaveBalance'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leavebalance_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leavebalance_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete leavebalance')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'LeaveBalance',
            "leavebalance_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('leavebalance_list')
        if workflow_authorize is True:
            return redirect('leavebalance_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveBalance'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leavebalance_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete LeaveBalance')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leavebalance_list')
            
            form = LeaveBalanceLiveForm(request.POST, inintial=record['LeaveBalance'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveBalance'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leavebalance_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'leavebalance_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveBalanceTempPAForm(initial=record)
            form = LeaveBalanceLiveForm(
                initial={**record['LeaveBalance'],},
                staff_choice=staff_records,leave_type_choice=leave_type_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveBalance',
            'data':record,
            "pa": True, 'leavebalance': 'active', 'leavebalance_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leavebalance_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def leavebalance_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing LeaveBalance entry and move it to the live table.
    Retrieves the entry from LeaveBalanceTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to LeaveBalanceLive
    and an optional history record is created in LeaveBalanceHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the LeaveBalance entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'LeaveBalance'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('leavebalance_list') 
            return redirect('leavebalance_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'leavebalance_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def leaverequest_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')

        form=LeaveRequestLiveForm(leave_type_choice=leave_type_records)
        print("form***************",form)
        
        if request.method == 'POST':
            no_of_days=request.POST.get("no_of_days")
            print("333333333333333333",no_of_days)
            form = LeaveRequestLiveForm(request.POST,files = request.FILES,leave_type_choice=leave_type_records)
            print('form@@@@@@@@@@@@@@@',form)
            # temp_form = LeaveRequestTempForm(request.POST,files = request.FILES,staff_choice=staff_records,leave_type_choice=leave_type_records)
            if form.is_valid() :
                MSID= get_service_plan('create leaverequest')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                print('cleaned_data************',cleaned_data)
                no_of_days = cleaned_data.get('no_of_days')
                cleaned_data['no_of_days'] = no_of_days

                files, cleaned_data = image_filescreate(cleaned_data)
                data = {
                    'ms_id':MSID,
                    'ms_payload': json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)
                # print('response**************',response.json())

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'
        }
        template_name = 'leaverequest_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


# @custom_login_required
# def leaverequest_create(request):
#     try:
#         token = request.session['user_token']
        
#         # Fetch staff records
#         MSID = get_service_plan('view staff')
#         if MSID is None:
#             print('MSID not found')
        
#         data = {
#             'ms_id': MSID,
#             'ms_payload': {}
#         }
#         json_data = json.dumps(data)
#         response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

#         # Check if the response contains data
#         if 'data' in response:
#             staff_records = response['data']
#         else:
#             print('Data not found in response')
        
#         # Fetch leave type records
#         MSID = get_service_plan('view leavetype')
#         if MSID is None:
#             print('MSID not found')

#         data = {
#             'ms_id': MSID,
#             'ms_payload': {}
#         }
#         json_data = json.dumps(data)
#         response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

#         # Check if the response contains data
#         if 'data' in response:
#             leave_type_records = response['data']
#         else:
#             print('Data not found in response')

#         # Initialize the form
#         form = LeaveRequestLiveForm(leave_type_choice=leave_type_records)

#         # Initialize available_balance with a default value (0)
#         available_balance = 0

#         # Handle form submission
#         if request.method == 'POST':
#             no_of_days = request.POST.get("no_of_days")
#             print("No. of Days: ", no_of_days)
            
#             form = LeaveRequestLiveForm(request.POST, files=request.FILES, leave_type_choice=leave_type_records)
#             print('Form:', form)

#             if form.is_valid():
#                 # Fetch MSID for create leaverequest
#                 MSID = get_service_plan('create leaverequest')
#                 if MSID is None:
#                     print('MSID not found')

#                 staff = StaffLive.objects.get(user=request.user)
#                 leave_type_code = request.GET.get('leave_type')
                
#                 # Fetch available balance
#                 leave_balance = LeaveBalanceLive.objects.filter(staff=staff, leave_type__code=leave_type_code).first()
#                 available_balance = leave_balance.available_balance if leave_balance else 0

#                 # Update available_balance in the form data
#                 form.cleaned_data['available_balance'] = available_balance
                
#                 cleaned_data = form.cleaned_data
#                 print('Cleaned Data:', cleaned_data)

#                 no_of_days = cleaned_data.get('no_of_days')
#                 cleaned_data['no_of_days'] = no_of_days

#                 # Handle image files if needed
#                 files, cleaned_data = image_filescreate(cleaned_data)
                
#                 # Prepare data to send in API request
#                 data = {
#                     'ms_id': MSID,
#                     'ms_payload': json.dumps(cleaned_data) if files else cleaned_data
#                 }

#                 json_data = data if files else json.dumps(data)
#                 response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token, files)

#                 if response['status_code'] == 0:
#                     messages.info(request, "Well Done..! Application Submitted..")
#                     return redirect('leaverequest_list')
#                 else:
#                     messages.info(request, "Oops..! Application Failed to Submit..")
#             else:
#                 print('Form Errors:', form.errors)

#         # Pass context to the template
#         context = {
#             "form": form,
#             "screen_name": 'LeaveRequest',
#             "leaverequest": 'active',
#             "leaverequest_show": 'show',
#             "available_balance": available_balance,  # Now available_balance is guaranteed to be defined
#         }

#         # Render the template
#         template_name = 'leaverequest_create.html'
#         return render(request, template_name, context)

#     except Exception as error:
#         return render(request, '500.html', {'error': error})


@custom_login_required
def leaverequest_list(request):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view leaverequest')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        print('==record==',record)
        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']

        print('obj',obj)
        print('==obj pa',obj_pa)
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])
        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        print('self_authorized',self_authorized)
        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'}
        template_name = 'leaverequest_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})



@custom_login_required
def leaverequest_pa(request, pk):
    # try:

        token = request.session['user_token']

        MSID= get_service_plan('pa leaverequest')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'LeaveRequest',
            "leaverequest_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        print("json_data&&&&&",json_data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        print("response@@@@@@@@@@@@",response)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        #print("json_data11111111111",json_data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        #print("user_data11111111111",user_data)

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                print("eeeeeeeeeeeeee")
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk, 
                    'app_name':APP_NAME,
                    'model_name':'LeaveRequest',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                print("json_data************",json_data)

                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leaverequest_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data LeaveRequest')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leaverequest_list')
            
            form = LeaveRequestLiveForm(request.POST, inintial=master_view['leaverequest'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveRequest'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'
                }
                template_name = 'leaverequest_create.html'
                return render(request, template_name, context)
        else:
            print('===master view===',master_view)
            #form = LeaveRequestTempPAForm(initial=master_view['LeaveRequest'])
            form = LeaveRequestLiveForm(
                initial={**master_view['leaverequest'],"leave_type":master_view["leaverequest"]["leave_type"]	if	master_view["leaverequest"]["leave_type"]	else	None},
                leave_type_choice=leave_type_records
            )

        #     form = LeaveRequestLiveForm(
        #     request.POST,
        #     initial={**master_view['leaverequest'], 
                     
        #              "leave_type": master_view["leaverequest"].get("leave_type")},
        #      # Pass the staff records separately
        #     leave_type_choice=leave_type_records  # Pass leave type records separately
        #  )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveRequest',
            "pa": True, 'leaverequest': 'active', 'leaverequest_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        # print('context ', context)
        template_name = 'leaverequest_create.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


# @custom_login_required
# def leaverequest_pa(request, pk):
#     # try:
#     token = request.session['user_token']

#     MSID = get_service_plan('pa leaverequest')
#     if MSID is None:
#         print('MISID not found')
#     payload_form = {
#         'model_name': 'LeaveRequest',
#         "leaverequest_id": pk
#     }
#     data = {
#         'ms_id': MSID,
#         'ms_payload': payload_form
#     }
#     json_data = json.dumps(data)
#     response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
#     master_view = response['data'][0]

#     work_flow_type = master_view['workflow_data']['workflow_type']

#     MSID = get_service_plan('get user')
#     if MSID is None:
#         print('MISID not found')
#     payload_form = {}
#     data = {
#         'ms_id': MSID,
#         'ms_payload': payload_form
#     }
#     json_data = json.dumps(data)
#     response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
#     user_data = response['data']

#     MSID = get_service_plan('view staff')
#     if MSID is None:
#         print('MSID not found')

#     data = {
#         'ms_id': MSID,
#         'ms_payload': {}
#     }
#     json_data = json.dumps(data)
#     response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

#     # Check if the response contains data
#     if 'data' in response:
#         staff_records = response['data']
#     else:
#         print('Data not found in response')

#     MSID = get_service_plan('view leavetype')
#     if MSID is None:
#         print('MSID not found')

#     data = {
#         'ms_id': MSID,
#         'ms_payload': {}
#     }

#     json_data = json.dumps(data)
#     response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

#     # Check if the response contains data
#     if 'data' in response:
#         leave_type_records = response['data']
#     else:
#         print('Data not found in response')

#     if request.method == 'POST':
#         send_to_authorized = request.POST.get('send_to_authorized')
#         approval_user_id = request.POST.get('user_id')
#         authorize_btn = request.POST.get('authorize')

#         if authorize_btn == 'authorize':
#             MSID = get_service_plan('authorize data')
#             if MSID is None:
#                 print('MISID not found')
#             payload_form = {
#                 "pk": pk,
#                 'app_name': APP_NAME,
#                 'model_name': 'LeaveRequest',
#                 'work_flow_type': work_flow_type
#             }
#             data = {
#                 'ms_id': MSID,
#                 'ms_payload': payload_form
#             }
#             json_data = json.dumps(data)
#             response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
#             if response['status_code'] == 0:
#                 messages.info(request, "Well Done..! Application Submitted..")
#                 return redirect('leaverequest_list')
#             else:
#                 messages.info(request, "Oops..! Application Failed to Submit..")
#                 return redirect('leaverequest_list')

#         if send_to_authorized == 's2a':
#             MSID = get_service_plan('authorize request data LeaveRequest')
#             if MSID is None:
#                 print('MISID not found')
#             payload_form = {
#                 "table_name": master_view['table_data']['id'],
#                 "pk": pk,
#                 "approval_user_id": approval_user_id
#             }
#             data = {
#                 'ms_id': MSID,
#                 'ms_payload': payload_form
#             }
#             json_data = json.dumps(data)
#             response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
#             if response['status_code'] == 0:
#                 messages.info(request, "Sent for authorization")
#                 return redirect('leaverequest_list')
#             else:
#                 messages.info(request, "Not Sent To authorization")
#                 return redirect('leaverequest_list')

#         # Initialize form with initial data and choices passed separately
#         form = LeaveRequestLiveForm(
#             request.POST,
#             initial={**master_view['leaverequest'], 
#                      "staff": master_view["leaverequest"].get("staff"), 
#                      "leave_type": master_view["leaverequest"].get("leave_type")},
#             staff_choice=staff_records,  # Pass the staff records separately
#             leave_type_choice=leave_type_records  # Pass leave type records separately
#         )

#         if form.is_valid():
#             MSID = get_service_plan('check with data')
#             if MSID is None:
#                 print('MISID not found')
#             payload_form = {
#                 "pk": pk,
#                 'app_name': APP_NAME,
#                 'model_name': 'LeaveRequest'
#             }
#             data = {
#                 'ms_id': MSID,
#                 'ms_payload': payload_form
#             }
#             json_data = json.dumps(data)
#             response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

#             if response['status_code'] == 0:
#                 messages.info(request, "Sent for authorization")
#                 return redirect('leaverequest_list')
#             else:
#                 messages.info(request, "Error in maker checker validation")
#                 print('Error in maker checker validation')

#             context = {
#                 "message": 'You did not have access to approve this record',
#                 "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'
#             }
#             template_name = 'leaverequest_create.html'
#             return render(request, template_name, context)

#     else:
#         # Initialize form for GET request
#         form = LeaveRequestLiveForm(
#             initial={**master_view['leaverequest'], 
#                      "staff": master_view["leaverequest"].get("staff"), 
#                      "leave_type": master_view["leaverequest"].get("leave_type")},
#             staff_choice=staff_records,  # Pass staff records here
#             leave_type_choice=leave_type_records  # Pass leave type records here
#         )

#     context = {
#         "message": "Update the details as needed.",
#         "form": form, 'user_record': user_data,
#         "screen_name": 'LeaveRequest',
#         "pa": True, 'leaverequest': 'active', 'leaverequest_show': 'show',
#         'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],
#         'is_send_to_authorize': master_view['workflow_data']['send_to_authorized'], 'code': pk,
#     }
#     print('context ', context)
#     template_name = 'leaverequest_create.html'
#     return render(request, template_name, context)


@custom_login_required
def leaverequest_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'LeaveRequest'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leaverequest_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leaverequest_list')
        

        MSID= get_service_plan('view leaverequest tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leaverequest_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view leaverequest live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leaverequest_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update leaverequest temp')
            if MSID is None:
                print('MISID not found')
            form = LeaveRequestLiveUpdateForm(request.POST,leave_type_choice=leave_type_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('leaverequest_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = LeaveRequestLiveUpdateForm(initial=master_type_live,leave_type_choice=leave_type_records)
            if master_type_temp and master_type_live:
                form = LeaveRequestLiveUpdateForm(initial=master_type_temp,leave_type_choice=leave_type_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'
            }
            template_name = 'leaverequest_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaverequest_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view leaverequest single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = LeaveRequestLiveForm(initial=record)  

        if record:
            # form = LeaveRequestLiveForm(initial=record,staff_choice=staff_records,leave_type_choice=leave_type_records)
            form = LeaveRequestLiveForm(initial=record,leave_type_choice=leave_type_records)
        else:
            form = LeaveRequestLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'LeaveRequest', 'leaverequest': 'active', 'leaverequest_show': 'show'
        }
        template_name = 'leaverequest_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaverequest_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'LeaveRequest'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leaverequest_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leaverequest_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view leavetype')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_type_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete leaverequest')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'LeaveRequest',
            "leaverequest_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('leaverequest_list')
        if workflow_authorize is True:
            return redirect('leaverequest_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveRequest'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leaverequest_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete LeaveRequest')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leaverequest_list')
            
            form = LeaveRequestLiveForm(request.POST, inintial=record['LeaveRequest'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveRequest'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaverequest_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'leaverequest_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveRequestTempPAForm(initial=record)
            form = LeaveRequestLiveForm(
                initial={**record['LeaveRequest'],},
                staff_choice=staff_records,leave_type_choice=leave_type_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveRequest',
            'data':record,
            "pa": True, 'leaverequest': 'active', 'leaverequest_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leaverequest_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def leaverequest_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing LeaveRequest entry and move it to the live table.
    Retrieves the entry from LeaveRequestTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to LeaveRequestLive
    and an optional history record is created in LeaveRequestHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the LeaveRequest entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'LeaveRequest'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('leaverequest_list') 
            return redirect('leaverequest_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'leaverequestauth_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def payroll_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
        print("response****",response)
        record = response['data'][0]

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data'][0]['obj']
        else:
            print('Data not found in response')
        form=PayrollLiveForm(staff_id_choice=staff_id_records)
        print("pay rol",staff_id_records)
        if request.method == 'POST':
            form = PayrollLiveForm(request.POST,files = request.FILES,staff_id_choice=staff_id_records)
            # temp_form = PayrollTempForm(request.POST,files = request.FILES,staff_id_choice=staff_id_records)
            if form.is_valid() :
                MSID= get_service_plan('create payroll')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['period_start'] is not None:           
                                    cleaned_data['period_start'] = cleaned_data['period_start'].strftime('%Y-%m-%d')
                if cleaned_data['period_end'] is not None:           
                                    cleaned_data['period_end'] = cleaned_data['period_end'].strftime('%Y-%m-%d')
                if cleaned_data['date_processed'] is not None:           
                                    cleaned_data['date_processed'] = cleaned_data['date_processed'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            'all':staff_id_records,
            "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
        }
        template_name = 'payslip.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def payslipview(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('payslipview')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {
                #  'staff_id':staff_id,
            }
        }

        json_data = json.dumps(data)
        print("json_data************",json_data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
        print("response0000000000*",response)
        record = response['data'][0]
        print("^^^^^record",record)


        
        # if request.method == 'POST':
        #     

        #         data = {
        #             'ms_id':MSID,
        #             'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
        #         } 
               
        #         json_data = data if files else json.dumps(data)
        #         response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

        #         if response['status_code'] ==  0:                  
        #             messages.info(request, "Well Done..! Application Submitted..")
        #             return redirect('payroll_list')
        #         else:
        #             messages.info(request, "Oops..! Application Failed to Submitted..")
        #     else:
        #         print('errorss',form.errors) 
    
        # context = {
        #     "form": form,
        #     'all':staff_id_records,
        #     "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
        # }
        template_name = 'payslip.html'
        return render(request, template_name,)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def payroll_list(request):
    # try:

        token = request.session['user_token']

        MSID= get_service_plan('view payroll')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        print("response******",response)
        record = response['data'][0]
        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
        print("response**&&&&&&&&**",response)
        record = response['data'][0]

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data'][0]['obj']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            print("paaaaaaaaaaaaaarrrrrrrrrrrrrrtttttttttttt",request.POST.get("employeeName"))
            staff_id=request.POST.get("employeeName"),
            start_date=request.POST.get("startdate")
            print("start_date*****",start_date)
            end_date=request.POST.get("enddate")
            print("end_date*****",end_date)
            staff_id=staff_id[0]
            MSID = get_service_plan('payslipview')
            if MSID is None:
                print('MSID not found')

            data = {
            'ms_id': MSID,
            'ms_payload': {
                'staff_id':staff_id,
            }
            }

            json_data = json.dumps(data)
            print("json_data************",json_data)
            response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
            print("response0000000000*",response)
            record = response['data'][0]
            staff_details=record['staff_details']
            deductions=record['deductions']
            social_security=record['social_security']
            benefits=record['benefits']
            lop_details=record['lop_details']
            summary=record['summary']

            
            
            
            
            

           

            return render(request,'payslip.html',{"staff_details":staff_details,'deductions':deductions,'social_security':social_security,'benefits':benefits,'lop_details':lop_details,'summary':summary,'start_date':start_date,'end_date':end_date})



             
             

        context = {
             
            'obj': obj,'app_name':APP_NAME,
            'all':staff_id_records,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
        }
        template_name = 'payroll_list.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def payroll_value(request):
    try:
        token = request.session['user_token']
        if request.method == 'POST':
            staffid = request.POST.get('staffid')
            print("----")
            staffname = request.POST.get('staffname')
            deductions = request.POST.get('deductions')
            baseicsalary = request.POST.get('baseicsalary')
            benefits = request.POST.get('benefits')
            socialsecurity = request.POST.get('socialsecurity')
            staffnetpayable_id = request.POST.get('netpayable')
            startdate = request.POST.get('startdate')
            enddate = request.POST.get('enddate')

            # Print values for debugging
            print(f"Staff Name: {staffname}")
            print(f"Staff id: {staffid}")
            print(f"Deductions: {deductions}")
            print(f"Base Salary: {baseicsalary}")
            print(f"Benefits: {benefits}")
            print(f"Social Security: {socialsecurity}")
            print(f"Net Payable ID: {staffnetpayable_id}")
            MSID= get_service_plan('create payroll')
            if MSID is None:
                print('MISID not found')
                
           

            data = {
                'ms_id':MSID,
                'ms_payload':{
                     'staff_id':staffid,
                     'total_deductions':deductions,
                     'base_salary':baseicsalary,
                     'total_benefits':benefits,
                     'total_security_rates':socialsecurity,
                     'net_pay':staffnetpayable_id,
                     'period_start':startdate,
                     'period_end':enddate,

                }
            } 
            
            
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

            if response['status_code'] ==  0:                  
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('payroll_list')
            else:
                messages.info(request, "Oops..! Application Failed to Submitted..")



        
        return HttpResponse(f"Payroll processed for {staffname}")

    except Exception as error:
        return render(request, '500.html', {'error': error})


@custom_login_required
def payroll_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa payroll')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Payroll',
            "payroll_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Payroll',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('payroll_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Payroll')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('payroll_list')
            
            form = PayrollLiveForm(request.POST, inintial=master_view['payroll'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Payroll'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
                }
                template_name = 'payroll_create.html'
                return render(request, template_name, context)
        else:
            #form = PayrollTempPAForm(initial=master_view['Payroll'])
            form = PayrollLiveForm(
                initial={**master_view['payroll'],"staff_id":master_view["payroll"]["staff_id"]	if	master_view["payroll"]["staff_id"]	else	None},
                staff_id_choice=staff_id_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Payroll',
            "pa": True, 'payroll': 'active', 'payroll_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'payroll_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def payroll_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Payroll'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('payroll_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('payroll_list')
        

        MSID= get_service_plan('view payroll tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "payroll_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view payroll live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "payroll_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update payroll temp')
            if MSID is None:
                print('MISID not found')
            form = PayrollLiveUpdateForm(request.POST,staff_id_choice=staff_id_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['period_start'] is not None:           
                                    cleaned_data['period_start'] = cleaned_data['period_start'].strftime('%Y-%m-%d')
                if cleaned_data['period_end'] is not None:           
                                    cleaned_data['period_end'] = cleaned_data['period_end'].strftime('%Y-%m-%d')
                if cleaned_data['date_processed'] is not None:           
                                    cleaned_data['date_processed'] = cleaned_data['date_processed'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('payroll_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = PayrollLiveUpdateForm(initial=master_type_live,staff_id_choice=staff_id_records)
            if master_type_temp and master_type_live:
                form = PayrollLiveUpdateForm(initial=master_type_temp,staff_id_choice=staff_id_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
            }
            template_name = 'payroll_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def payroll_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view payroll single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = PayrollLiveForm(initial=record)  

        if record:
            form = PayrollLiveForm(initial=record,staff_id_choice=staff_id_records)
        else:
            form = PayrollLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Payroll', 'payroll': 'active', 'payroll_show': 'show'
        }
        template_name = 'payroll_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def payroll_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Payroll'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('payroll_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('payroll_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_id_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete payroll')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Payroll',
            "payroll_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('payroll_list')
        if workflow_authorize is True:
            return redirect('payroll_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Payroll'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('payroll_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Payroll')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('payroll_list')
            
            form = PayrollLiveForm(request.POST, inintial=record['Payroll'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Payroll'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('payroll_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'payroll_create.html'
                return render(request, template_name, context)
        else:
            #form = PayrollTempPAForm(initial=record)
            form = PayrollLiveForm(
                initial={**record['Payroll'],},
                staff_id_choice=staff_id_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Payroll',
            'data':record,
            "pa": True, 'payroll': 'active', 'payroll_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'payroll_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def payroll_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Payroll entry and move it to the live table.
    Retrieves the entry from PayrollTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to PayrollLive
    and an optional history record is created in PayrollHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Payroll entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Payroll'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('payroll_list') 
            return redirect('payroll_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'payroll_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def socialsecurityscheme_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view schemename')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            scheme_name_records = response['data']
        else:
            print('Data not found in response')
        form=SocialSecuritySchemeLiveForm(staff_choice=staff_records,scheme_name_choice=scheme_name_records)
        
        if request.method == 'POST':
            form = SocialSecuritySchemeLiveForm(request.POST,files = request.FILES,staff_choice=staff_records,scheme_name_choice=scheme_name_records)
            # temp_form = SocialSecuritySchemeTempForm(request.POST,files = request.FILES,staff_choice=staff_records,scheme_name_choice=scheme_name_records)
            if form.is_valid() :
                MSID= get_service_plan('create socialsecurityscheme')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'SocialSecurityScheme', 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show'
        }
        template_name = 'socialsecurityscheme_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def socialsecurityscheme_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view socialsecurityscheme')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'SocialSecurityScheme', 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show'
        }
        template_name = 'socialsecurityscheme_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def socialsecurityscheme_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa socialsecurityscheme')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'SocialSecurityScheme',
            "socialsecurityscheme_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view schemename')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            scheme_name_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SocialSecurityScheme',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('socialsecurityscheme_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data SocialSecurityScheme')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('socialsecurityscheme_list')
            
            form = SocialSecuritySchemeLiveForm(request.POST, inintial=master_view['socialsecurityscheme'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SocialSecurityScheme'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'SocialSecurityScheme', 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show'
                }
                template_name = 'socialsecurityscheme_create.html'
                return render(request, template_name, context)
        else:
            #form = SocialSecuritySchemeTempPAForm(initial=master_view['SocialSecurityScheme'])
            form = SocialSecuritySchemeLiveForm(
                initial={**master_view['socialsecurityscheme'],"staff":master_view["socialsecurityscheme"]["staff"]	if	master_view["socialsecurityscheme"]["staff"]	else	None,"scheme_name":master_view["socialsecurityscheme"]["scheme_name"]	if	master_view["socialsecurityscheme"]["scheme_name"]	else	None},
                staff_choice=staff_records,scheme_name_choice=scheme_name_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'SocialSecurityScheme',
            "pa": True, 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'socialsecurityscheme_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def socialsecurityscheme_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view schemename')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            scheme_name_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'SocialSecurityScheme'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('socialsecurityscheme_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('socialsecurityscheme_list')
        

        MSID= get_service_plan('view socialsecurityscheme tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "socialsecurityscheme_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view socialsecurityscheme live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "socialsecurityscheme_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update socialsecurityscheme temp')
            if MSID is None:
                print('MISID not found')
            form = SocialSecuritySchemeLiveUpdateForm(request.POST,staff_choice=staff_records,scheme_name_choice=scheme_name_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('socialsecurityscheme_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = SocialSecuritySchemeLiveUpdateForm(initial=master_type_live,staff_choice=staff_records,scheme_name_choice=scheme_name_records)
            if master_type_temp and master_type_live:
                form = SocialSecuritySchemeLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records,scheme_name_choice=scheme_name_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'SocialSecurityScheme', 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show'
            }
            template_name = 'socialsecurityscheme_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def socialsecurityscheme_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view schemename')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            scheme_name_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view socialsecurityscheme single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = SocialSecuritySchemeLiveForm(initial=record)  

        if record:
            form = SocialSecuritySchemeLiveForm(initial=record,staff_choice=staff_records,scheme_name_choice=scheme_name_records)
        else:
            form = SocialSecuritySchemeLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'SocialSecurityScheme', 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show'
        }
        template_name = 'socialsecurityscheme_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def socialsecurityscheme_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'SocialSecurityScheme'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('socialsecurityscheme_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('socialsecurityscheme_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view schemename')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            scheme_name_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete socialsecurityscheme')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'SocialSecurityScheme',
            "socialsecurityscheme_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('socialsecurityscheme_list')
        if workflow_authorize is True:
            return redirect('socialsecurityscheme_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SocialSecurityScheme'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('socialsecurityscheme_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete SocialSecurityScheme')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('socialsecurityscheme_list')
            
            form = SocialSecuritySchemeLiveForm(request.POST, inintial=record['SocialSecurityScheme'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'SocialSecurityScheme'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('socialsecurityscheme_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'socialsecurityscheme_create.html'
                return render(request, template_name, context)
        else:
            #form = SocialSecuritySchemeTempPAForm(initial=record)
            form = SocialSecuritySchemeLiveForm(
                initial={**record['SocialSecurityScheme'],},
                staff_choice=staff_records,scheme_name_choice=scheme_name_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'SocialSecurityScheme',
            'data':record,
            "pa": True, 'socialsecurityscheme': 'active', 'socialsecurityscheme_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'socialsecurityscheme_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def socialsecurityscheme_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing SocialSecurityScheme entry and move it to the live table.
    Retrieves the entry from SocialSecuritySchemeTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to SocialSecuritySchemeLive
    and an optional history record is created in SocialSecuritySchemeHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the SocialSecurityScheme entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'SocialSecurityScheme'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('socialsecurityscheme_list') 
            return redirect('socialsecurityscheme_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'socialsecurityscheme_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def staffshifthistory_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        form=StaffShiftHistoryLiveForm(staff_choice=staff_records,shift_choice=shift_records)
        
        if request.method == 'POST':
            form = StaffShiftHistoryLiveForm(request.POST,files = request.FILES,staff_choice=staff_records,shift_choice=shift_records)
            # temp_form = StaffShiftHistoryTempForm(request.POST,files = request.FILES,staff_choice=staff_records,shift_choice=shift_records)
            if form.is_valid() :
                MSID= get_service_plan('create staffshifthistory')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'StaffShiftHistory', 'staffshifthistory': 'active', 'staffshifthistory_show': 'show'
        }
        template_name = 'staffshifthistory_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshifthistory_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view staffshifthistory')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'StaffShiftHistory', 'staffshifthistory': 'active', 'staffshifthistory_show': 'show'
        }
        template_name = 'staffshifthistory_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshifthistory_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa staffshifthistory')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'StaffShiftHistory',
            "staffshifthistory_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftHistory',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staffshifthistory_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data StaffShiftHistory')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staffshifthistory_list')
            
            form = StaffShiftHistoryLiveForm(request.POST, inintial=master_view['staffshifthistory'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftHistory'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'StaffShiftHistory', 'staffshifthistory': 'active', 'staffshifthistory_show': 'show'
                }
                template_name = 'staffshifthistory_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffShiftHistoryTempPAForm(initial=master_view['StaffShiftHistory'])
            form = StaffShiftHistoryLiveForm(
                initial={**master_view['staffshifthistory'],"staff":master_view["staffshifthistory"]["staff"]	if	master_view["staffshifthistory"]["staff"]	else	None,"shift":master_view["staffshifthistory"]["shift"]	if	master_view["staffshifthistory"]["shift"]	else	None},
                staff_choice=staff_records,shift_choice=shift_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'StaffShiftHistory',
            "pa": True, 'staffshifthistory': 'active', 'staffshifthistory_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staffshifthistory_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshifthistory_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'StaffShiftHistory'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staffshifthistory_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staffshifthistory_list')
        

        MSID= get_service_plan('view staffshifthistory tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staffshifthistory_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view staffshifthistory live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staffshifthistory_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update staffshifthistory temp')
            if MSID is None:
                print('MISID not found')
            form = StaffShiftHistoryLiveUpdateForm(request.POST,staff_choice=staff_records,shift_choice=shift_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('staffshifthistory_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = StaffShiftHistoryLiveUpdateForm(initial=master_type_live,staff_choice=staff_records,shift_choice=shift_records)
            if master_type_temp and master_type_live:
                form = StaffShiftHistoryLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records,shift_choice=shift_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'StaffShiftHistory', 'staffshifthistory': 'active', 'staffshifthistory_show': 'show'
            }
            template_name = 'staffshifthistory_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshifthistory_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view staffshifthistory single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = StaffShiftHistoryLiveForm(initial=record)  

        if record:
            form = StaffShiftHistoryLiveForm(initial=record,staff_choice=staff_records,shift_choice=shift_records)
        else:
            form = StaffShiftHistoryLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'StaffShiftHistory', 'staffshifthistory': 'active', 'staffshifthistory_show': 'show'
        }
        template_name = 'staffshifthistory_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshifthistory_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'StaffShiftHistory'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staffshifthistory_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staffshifthistory_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete staffshifthistory')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'StaffShiftHistory',
            "staffshifthistory_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('staffshifthistory_list')
        if workflow_authorize is True:
            return redirect('staffshifthistory_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftHistory'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staffshifthistory_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete StaffShiftHistory')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staffshifthistory_list')
            
            form = StaffShiftHistoryLiveForm(request.POST, inintial=record['StaffShiftHistory'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftHistory'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshifthistory_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'staffshifthistory_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffShiftHistoryTempPAForm(initial=record)
            form = StaffShiftHistoryLiveForm(
                initial={**record['StaffShiftHistory'],},
                staff_choice=staff_records,shift_choice=shift_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'StaffShiftHistory',
            'data':record,
            "pa": True, 'staffshifthistory': 'active', 'staffshifthistory_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staffshifthistory_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def staffshifthistory_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing StaffShiftHistory entry and move it to the live table.
    Retrieves the entry from StaffShiftHistoryTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to StaffShiftHistoryLive
    and an optional history record is created in StaffShiftHistoryHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the StaffShiftHistory entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'StaffShiftHistory'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('staffshifthistory_list') 
            return redirect('staffshifthistory_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'staffshifthistory_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def staffshiftmapping_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        form=StaffShiftMappingLiveForm(staff_choice=staff_records,shift_choice=shift_records)
        
        if request.method == 'POST':
            form = StaffShiftMappingLiveForm(request.POST,files = request.FILES,staff_choice=staff_records,shift_choice=shift_records)
            # temp_form = StaffShiftMappingTempForm(request.POST,files = request.FILES,staff_choice=staff_records,shift_choice=shift_records)
            if form.is_valid() :
                MSID= get_service_plan('create staffshiftmapping')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'StaffShiftMapping', 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show'
        }
        template_name = 'staffshiftmapping_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshiftmapping_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view staffshiftmapping')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'StaffShiftMapping', 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show'
        }
        template_name = 'staffshiftmapping_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshiftmapping_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa staffshiftmapping')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'StaffShiftMapping',
            "staffshiftmapping_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftMapping',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staffshiftmapping_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data StaffShiftMapping')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staffshiftmapping_list')
            
            form = StaffShiftMappingLiveForm(request.POST, inintial=master_view['staffshiftmapping'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftMapping'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'StaffShiftMapping', 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show'
                }
                template_name = 'staffshiftmapping_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffShiftMappingTempPAForm(initial=master_view['StaffShiftMapping'])
            form = StaffShiftMappingLiveForm(
                initial={**master_view['staffshiftmapping'],"staff":master_view["staffshiftmapping"]["staff"]	if	master_view["staffshiftmapping"]["staff"]	else	None,"shift":master_view["staffshiftmapping"]["shift"]	if	master_view["staffshiftmapping"]["shift"]	else	None},
                staff_choice=staff_records,shift_choice=shift_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'StaffShiftMapping',
            "pa": True, 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staffshiftmapping_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshiftmapping_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'StaffShiftMapping'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staffshiftmapping_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staffshiftmapping_list')
        

        MSID= get_service_plan('view staffshiftmapping tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staffshiftmapping_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view staffshiftmapping live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "staffshiftmapping_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update staffshiftmapping temp')
            if MSID is None:
                print('MISID not found')
            form = StaffShiftMappingLiveUpdateForm(request.POST,staff_choice=staff_records,shift_choice=shift_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('staffshiftmapping_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = StaffShiftMappingLiveUpdateForm(initial=master_type_live,staff_choice=staff_records,shift_choice=shift_records)
            if master_type_temp and master_type_live:
                form = StaffShiftMappingLiveUpdateForm(initial=master_type_temp,staff_choice=staff_records,shift_choice=shift_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'StaffShiftMapping', 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show'
            }
            template_name = 'staffshiftmapping_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshiftmapping_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view staffshiftmapping single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = StaffShiftMappingLiveForm(initial=record)  

        if record:
            form = StaffShiftMappingLiveForm(initial=record,staff_choice=staff_records,shift_choice=shift_records)
        else:
            form = StaffShiftMappingLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'StaffShiftMapping', 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show'
        }
        template_name = 'staffshiftmapping_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def staffshiftmapping_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'StaffShiftMapping'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('staffshiftmapping_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('staffshiftmapping_list')
        
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view shiftmaster')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            shift_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete staffshiftmapping')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'StaffShiftMapping',
            "staffshiftmapping_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('staffshiftmapping_list')
        if workflow_authorize is True:
            return redirect('staffshiftmapping_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftMapping'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('staffshiftmapping_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete StaffShiftMapping')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('staffshiftmapping_list')
            
            form = StaffShiftMappingLiveForm(request.POST, inintial=record['StaffShiftMapping'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'StaffShiftMapping'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('staffshiftmapping_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'staffshiftmapping_create.html'
                return render(request, template_name, context)
        else:
            #form = StaffShiftMappingTempPAForm(initial=record)
            form = StaffShiftMappingLiveForm(
                initial={**record['StaffShiftMapping'],},
                staff_choice=staff_records,shift_choice=shift_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'StaffShiftMapping',
            'data':record,
            "pa": True, 'staffshiftmapping': 'active', 'staffshiftmapping_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'staffshiftmapping_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def staffshiftmapping_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing StaffShiftMapping entry and move it to the live table.
    Retrieves the entry from StaffShiftMappingTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to StaffShiftMappingLive
    and an optional history record is created in StaffShiftMappingHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the StaffShiftMapping entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'StaffShiftMapping'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('staffshiftmapping_list') 
            return redirect('staffshiftmapping_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'staffshiftmapping_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingschedule_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingprogram')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_program_records = response['data']
        else:
            print('Data not found in response')

        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staffs = response['data']
        else:
            print('Data not found in response')
        
        # Get staff list
        # staff_list = get_staff_list()  # Assuming this function returns a list of staff objects with 'code' and 'staff_name'

        form = TrainingScheduleLiveForm(training_program_choice=training_program_records,staff_choice=staffs)
        
        if request.method == 'POST':
            form = TrainingScheduleLiveForm(request.POST, files=request.FILES, training_program_choice=training_program_records,staff_choice=staffs)
            
            if form.is_valid():
                MSID = get_service_plan('create trainingschedule')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['start_date'] is not None:           
                    cleaned_data['start_date'] = cleaned_data['start_date'].strftime('%Y-%m-%d')
                if cleaned_data['end_date'] is not None:           
                    cleaned_data['end_date'] = cleaned_data['end_date'].strftime('%Y-%m-%d')

                # Handling files (if any)
                files, cleaned_data = image_filescreate(cleaned_data)

                # Prepare data for the API call
                data = {
                    'ms_id': MSID,
                    'ms_payload': json.dumps(cleaned_data) if files else cleaned_data
                }
                print("***********data",data)

                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token, files)

                if response['status_code'] == 0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submit..")
            else:
                print('Form errors:', form.errors)
    
        context = {
            "form": form,
            "screen_name": 'TrainingSchedule', 
            'trainingschedule': 'active', 
            'trainingschedule_show': 'show'
        }
        template_name = 'trainingschedule_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request, '500.html', {'error': error})

        
@custom_login_required
def trainingschedule_list(request):
    # try:

        token = request.session['user_token']

        MSID= get_service_plan('view trainingschedule')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        print("recoreeeeee",record)

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingSchedule', 'trainingschedule': 'active', 'trainingschedule_show': 'show'
        }
        template_name = 'trainingschedule_list.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def trainingschedule_pa(request, pk):
    # try:

        token = request.session['user_token']

        MSID= get_service_plan('pa trainingschedule')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TrainingSchedule',
            "trainingschedule_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        print("json_data*********",json_data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]
        print("master_view*********",master_view)

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

        MSID= get_service_plan('view staff')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        print("KKKKKKKK",json_data)


        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)

        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

       
        MSID = get_service_plan('view trainingprogram')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_program_records = response['data']
        else:
            print('Data not found in response')


        form = TrainingScheduleLiveForm(training_program_choice=training_program_records)

        if request.method == 'POST':
            form = TrainingScheduleLiveForm(request.POST, files=request.FILES, training_program_choice=training_program_records)

            print("#######form",form)
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingSchedule',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingschedule_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TrainingSchedule')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingschedule_list')
            
            form = TrainingScheduleLiveForm(request.POST, inintial=master_view['trainingschedule'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingSchedule'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TrainingSchedule', 'trainingschedule': 'active', 'trainingschedule_show': 'show'
                }
                template_name = 'trainingschedule_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingScheduleTempPAForm(initial=master_view['TrainingSchedule'])
            form = TrainingScheduleLiveForm(
                initial={**master_view['trainingschedule'],"training_program":master_view["trainingschedule"]["training_program"]	if	master_view["trainingschedule"]["training_program"]	else	None,"staff":master_view["trainingschedule"]["staff"]	if	master_view["trainingschedule"]["staff"]	else	None},
                training_program_choice=training_program_records,staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingSchedule',
            "pa": True, 'trainingschedule': 'active', 'trainingschedule_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingschedule_create.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def trainingschedule_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingprogram')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_program_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TrainingSchedule'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingschedule_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingschedule_list')
        

        MSID= get_service_plan('view trainingschedule tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingschedule_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view trainingschedule live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingschedule_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update trainingschedule temp')
            if MSID is None:
                print('MISID not found')
            form = TrainingScheduleLiveUpdateForm(request.POST,training_program_choice=training_program_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['start_date'] is not None:           
                                    cleaned_data['start_date'] = cleaned_data['start_date'].strftime('%Y-%m-%d')
                if cleaned_data['end_date'] is not None:           
                                    cleaned_data['end_date'] = cleaned_data['end_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('trainingschedule_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TrainingScheduleLiveUpdateForm(initial=master_type_live,training_program_choice=training_program_records)
            if master_type_temp and master_type_live:
                form = TrainingScheduleLiveUpdateForm(initial=master_type_temp,training_program_choice=training_program_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TrainingSchedule', 'trainingschedule': 'active', 'trainingschedule_show': 'show'
            }
            template_name = 'trainingschedule_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingschedule_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingprogram')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_program_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view trainingschedule single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TrainingScheduleLiveForm(initial=record)  

        if record:
            form = TrainingScheduleLiveForm(initial=record,training_program_choice=training_program_records)
        else:
            form = TrainingScheduleLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TrainingSchedule', 'trainingschedule': 'active', 'trainingschedule_show': 'show'
        }
        template_name = 'trainingschedule_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingschedule_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TrainingSchedule'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingschedule_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingschedule_list')
        
       
        MSID = get_service_plan('view trainingprogram')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_program_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete trainingschedule')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TrainingSchedule',
            "trainingschedule_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('trainingschedule_list')
        if workflow_authorize is True:
            return redirect('trainingschedule_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingSchedule'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingschedule_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TrainingSchedule')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingschedule_list')
            
            form = TrainingScheduleLiveForm(request.POST, inintial=record['TrainingSchedule'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingSchedule'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingschedule_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'trainingschedule_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingScheduleTempPAForm(initial=record)
            form = TrainingScheduleLiveForm(
                initial={**record['TrainingSchedule'],},
                training_program_choice=training_program_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingSchedule',
            'data':record,
            "pa": True, 'trainingschedule': 'active', 'trainingschedule_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingschedule_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def trainingschedule_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TrainingSchedule entry and move it to the live table.
    Retrieves the entry from TrainingScheduleTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TrainingScheduleLive
    and an optional history record is created in TrainingScheduleHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TrainingSchedule entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TrainingSchedule'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingschedule_list') 
            return redirect('trainingschedule_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'trainingschedule_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def taskprogress_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view task')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            task_records = response['data']
        else:
            print('Data not found in response')
        form=TaskProgressLiveForm(task_choice=task_records)
        
        if request.method == 'POST':
            form = TaskProgressLiveForm(request.POST,files = request.FILES,task_choice=task_records)
            # temp_form = TaskProgressTempForm(request.POST,files = request.FILES,task_choice=task_records)
            if form.is_valid() :
                MSID= get_service_plan('create taskprogress')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['progress_date'] is not None:           
                                    cleaned_data['progress_date'] = cleaned_data['progress_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'TaskProgress', 'taskprogress': 'active', 'taskprogress_show': 'show'
        }
        template_name = 'taskprogress_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def taskprogress_list(request):
    # try:

        token = request.session['user_token']

        MSID= get_service_plan('view taskprogress')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TaskProgress', 'taskprogress': 'active', 'taskprogress_show': 'show'
        }
        template_name = 'taskprogress_list.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def taskprogress_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa taskprogress')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TaskProgress',
            "taskprogress_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view task')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            task_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TaskProgress',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('taskprogress_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TaskProgress')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('taskprogress_list')
            
            form = TaskProgressLiveForm(request.POST, inintial=master_view['taskprogress'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TaskProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TaskProgress', 'taskprogress': 'active', 'taskprogress_show': 'show'
                }
                template_name = 'taskprogress_create.html'
                return render(request, template_name, context)
        else:
            #form = TaskProgressTempPAForm(initial=master_view['TaskProgress'])
            form = TaskProgressLiveForm(
                initial={**master_view['taskprogress'],"task":master_view["taskprogress"]["task"]	if	master_view["taskprogress"]["task"]	else	None},
                task_choice=task_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TaskProgress',
            "pa": True, 'taskprogress': 'active', 'taskprogress_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'taskprogress_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def taskprogress_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view task')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            task_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TaskProgress'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('taskprogress_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('taskprogress_list')
        

        MSID= get_service_plan('view taskprogress tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "taskprogress_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view taskprogress live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "taskprogress_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update taskprogress temp')
            if MSID is None:
                print('MISID not found')
            form = TaskProgressLiveUpdateForm(request.POST,task_choice=task_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['progress_date'] is not None:           
                                    cleaned_data['progress_date'] = cleaned_data['progress_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('taskprogress_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TaskProgressLiveUpdateForm(initial=master_type_live,task_choice=task_records)
            if master_type_temp and master_type_live:
                form = TaskProgressLiveUpdateForm(initial=master_type_temp,task_choice=task_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TaskProgress', 'taskprogress': 'active', 'taskprogress_show': 'show'
            }
            template_name = 'taskprogress_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def taskprogress_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view task')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            task_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view taskprogress single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TaskProgressLiveForm(initial=record)  

        if record:
            form = TaskProgressLiveForm(initial=record,task_choice=task_records)
        else:
            form = TaskProgressLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TaskProgress', 'taskprogress': 'active', 'taskprogress_show': 'show'
        }
        template_name = 'taskprogress_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def taskprogress_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TaskProgress'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('taskprogress_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('taskprogress_list')
        
       
        MSID = get_service_plan('view task')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            task_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete taskprogress')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TaskProgress',
            "taskprogress_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('taskprogress_list')
        if workflow_authorize is True:
            return redirect('taskprogress_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TaskProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('taskprogress_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TaskProgress')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('taskprogress_list')
            
            form = TaskProgressLiveForm(request.POST, inintial=record['TaskProgress'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TaskProgress'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('taskprogress_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'taskprogress_create.html'
                return render(request, template_name, context)
        else:
            #form = TaskProgressTempPAForm(initial=record)
            form = TaskProgressLiveForm(
                initial={**record['TaskProgress'],},
                task_choice=task_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TaskProgress',
            'data':record,
            "pa": True, 'taskprogress': 'active', 'taskprogress_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'taskprogress_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def taskprogress_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TaskProgress entry and move it to the live table.
    Retrieves the entry from TaskProgressTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TaskProgressLive
    and an optional history record is created in TaskProgressHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TaskProgress entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TaskProgress'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('taskprogress_list') 
            return redirect('taskprogress_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'taskprogress_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def hiringdecision_create(request):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
        form=HiringDecisionLiveForm(candidate_choice=candidate_records)
        
        if request.method == 'POST':
            form = HiringDecisionLiveForm(request.POST,files = request.FILES,candidate_choice=candidate_records)
            # temp_form = HiringDecisionTempForm(request.POST,files = request.FILES,candidate_choice=candidate_records)
            if form.is_valid() :
                MSID= get_service_plan('create hiringdecision')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['decision_date'] is not None:           
                                    cleaned_data['decision_date'] = cleaned_data['decision_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'HiringDecision', 'hiringdecision': 'active', 'hiringdecision_show': 'show'
        }
        template_name = 'hiringdecision_create.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def hiringdecision_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view hiringdecision')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'HiringDecision', 'hiringdecision': 'active', 'hiringdecision_show': 'show'
        }
        template_name = 'hiringdecision_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def hiringdecision_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa hiringdecision')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'HiringDecision',
            "hiringdecision_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'HiringDecision',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('hiringdecision_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data HiringDecision')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('hiringdecision_list')
            
            form = HiringDecisionLiveForm(request.POST, inintial=master_view['hiringdecision'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'HiringDecision'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'HiringDecision', 'hiringdecision': 'active', 'hiringdecision_show': 'show'
                }
                template_name = 'hiringdecision_create.html'
                return render(request, template_name, context)
        else:
            #form = HiringDecisionTempPAForm(initial=master_view['HiringDecision'])
            form = HiringDecisionLiveForm(
                initial={**master_view['hiringdecision'],"candidate":master_view["hiringdecision"]["candidate"]	if	master_view["hiringdecision"]["candidate"]	else	None},
                candidate_choice=candidate_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'HiringDecision',
            "pa": True, 'hiringdecision': 'active', 'hiringdecision_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'hiringdecision_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def hiringdecision_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'HiringDecision'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('hiringdecision_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('hiringdecision_list')
        

        MSID= get_service_plan('view hiringdecision tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "hiringdecision_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view hiringdecision live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "hiringdecision_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update hiringdecision temp')
            if MSID is None:
                print('MISID not found')
            form = HiringDecisionLiveUpdateForm(request.POST,candidate_choice=candidate_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['decision_date'] is not None:           
                                    cleaned_data['decision_date'] = cleaned_data['decision_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('hiringdecision_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = HiringDecisionLiveUpdateForm(initial=master_type_live,candidate_choice=candidate_records)
            if master_type_temp and master_type_live:
                form = HiringDecisionLiveUpdateForm(initial=master_type_temp,candidate_choice=candidate_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'HiringDecision', 'hiringdecision': 'active', 'hiringdecision_show': 'show'
            }
            template_name = 'hiringdecision_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def hiringdecision_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view hiringdecision single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = HiringDecisionLiveForm(initial=record)  

        if record:
            form = HiringDecisionLiveForm(initial=record,candidate_choice=candidate_records)
        else:
            form = HiringDecisionLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'HiringDecision', 'hiringdecision': 'active', 'hiringdecision_show': 'show'
        }
        template_name = 'hiringdecision_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def hiringdecision_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'HiringDecision'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('hiringdecision_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('hiringdecision_list')
        
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete hiringdecision')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'HiringDecision',
            "hiringdecision_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('hiringdecision_list')
        if workflow_authorize is True:
            return redirect('hiringdecision_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'HiringDecision'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('hiringdecision_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete HiringDecision')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('hiringdecision_list')
            
            form = HiringDecisionLiveForm(request.POST, inintial=record['HiringDecision'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'HiringDecision'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('hiringdecision_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'hiringdecision_create.html'
                return render(request, template_name, context)
        else:
            #form = HiringDecisionTempPAForm(initial=record)
            form = HiringDecisionLiveForm(
                initial={**record['HiringDecision'],},
                candidate_choice=candidate_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'HiringDecision',
            'data':record,
            "pa": True, 'hiringdecision': 'active', 'hiringdecision_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'hiringdecision_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def hiringdecision_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing HiringDecision entry and move it to the live table.
    Retrieves the entry from HiringDecisionTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to HiringDecisionLive
    and an optional history record is created in HiringDecisionHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the HiringDecision entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'HiringDecision'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('hiringdecision_list') 
            return redirect('hiringdecision_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'hiringdecision_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def interview_create(request,pk):
    # try:
        print("pk",pk)
        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
             
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')
        form=InterviewLiveForm(interviewer_name_choice=interviewer_name_records)
        
        if request.method == 'POST':
            form = InterviewLiveForm(request.POST,files = request.FILES,interviewer_name_choice=interviewer_name_records)
            # temp_form = InterviewTempForm(request.POST,files = request.FILES,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)
            if form.is_valid() :
                MSID= get_service_plan('candidate interview')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['interview_date'] is not None:                
                                    cleaned_data['interview_date'] = cleaned_data['interview_date'].strftime('%Y-%m-%d %H:%M:%S')
                print("pk",pk)
                files, cleaned_data = image_filescreate(cleaned_data)
                cleaned_data['candidate'] = pk
                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data,
                } 
                print("gsdgsgd",data) 
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('candidate_list_interview')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
        }
        template_name = 'interview_create.html'
        return render(request, template_name, context)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def interview_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view interview')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
        }
        template_name = 'interview_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def interview_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa interview')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'Interview',
            "interview_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Interview',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('interview_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data Interview')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('interview_list')
            
            form = InterviewLiveForm(request.POST, inintial=master_view['interview'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Interview'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
                }
                template_name = 'interview_create.html'
                return render(request, template_name, context)
        else:
            #form = InterviewTempPAForm(initial=master_view['Interview'])
            form = InterviewLiveForm(
                initial={**master_view['interview'],"candidate":master_view["interview"]["candidate"]	if	master_view["interview"]["candidate"]	else	None,"interviewer_name":master_view["interview"]["interviewer_name"]	if	master_view["interview"]["interviewer_name"]	else	None},
                candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Interview',
            "pa": True, 'interview': 'active', 'interview_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'interview_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def interview_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'Interview'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('interview_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('interview_list')
        

        MSID= get_service_plan('view interview tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "interview_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view interview live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "interview_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update interview temp')
            if MSID is None:
                print('MISID not found')
            form = InterviewLiveUpdateForm(request.POST,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['interview_date'] is not None:                
                                    cleaned_data['interview_date'] = cleaned_data['interview_date'].strftime('%Y-%m-%d %H:%M:%S')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('interview_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = InterviewLiveUpdateForm(initial=master_type_live,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)
            if master_type_temp and master_type_live:
                form = InterviewLiveUpdateForm(initial=master_type_temp,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
            }
            template_name = 'interview_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def interview_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view interview single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = InterviewLiveForm(initial=record)  

        if record:
            form = InterviewLiveForm(initial=record,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)
        else:
            form = InterviewLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
        }
        template_name = 'interview_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def interview_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'Interview'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('interview_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('interview_list')
        
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete interview')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'Interview',
            "interview_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('interview_list')
        if workflow_authorize is True:
            return redirect('interview_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Interview'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('interview_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete Interview')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('interview_list')
            
            form = InterviewLiveForm(request.POST, inintial=record['Interview'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'Interview'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('interview_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'interview_create.html'
                return render(request, template_name, context)
        else:
            #form = InterviewTempPAForm(initial=record)
            form = InterviewLiveForm(
                initial={**record['Interview'],},
                candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'Interview',
            'data':record,
            "pa": True, 'interview': 'active', 'interview_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'interview_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def interview_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing Interview entry and move it to the live table.
    Retrieves the entry from InterviewTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to InterviewLive
    and an optional history record is created in InterviewHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the Interview entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'Interview'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('interview_list') 
            return redirect('interview_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'interview_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


import json
@custom_login_required
def leaveapproval_create1(request):
    # try:
        token = request.session['user_token']
        if request.method == 'POST':
                leave_request_id = request.POST.get('leave_request_id')
                action = request.POST.get('action')
                comments = request.POST.get('comments')
                print("===============leave_request_id",leave_request_id)
                print("===============action",action)
                print("===============comments",comments)
                MSID = get_service_plan('create leaveapproval1')
                if MSID is None:
                    print('MISID not found')
                cleaned_data = {
                     "leave_request": leave_request_id,
                     "status_level": action,
                     "comments": comments,}
                data = {
                    'ms_id': MSID,
                    'ms_payload': cleaned_data
                }
                print('====DATA',data)
                # Ensure response is in dictionary form
                # json_data = data if cleaned_data else json.dumps(data)
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
                print("==============response", response)
                if response['status_code'] == 0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submit..")

        return redirect("leaveapproval_list")

        context = {
            "screen_name": 'LeaveApproval', 'leaveapproval': 'active', 'leaveapproval_show': 'show'
        }
        #template_name = 'leaveapproval_create.html'

       # return render(request,template_name, context)
    # except Exception as error:
    #     return render(request, '500.html', {'error': error})

# @custom_login_required
# def leaveapproval_create(request):
#     # try:
#         token = request.session['user_token']
#         form = LeaveApprovalLiveForm(
#         )
#         if request.method == 'POST':
#             leave_request_id = request.POST.get('leave_request_id')
#             action = request.POST.get('action')
#             comments = request.POST.get('comments')
#             print("===============",leave_request_id)
#             print("===============",action)
#             print("===============",comments)
#             print("***********")

            
#             MSID = get_service_plan('create leaveapproval1')
#             if MSID is None:
#                 print('MISID not found')

#                 # Send request to update leave approval
#             # Validate action and comments
#             cleaned_data = {
#                     'leave_request': leave_request_id,
#                     'status_level': action,
#                     'comments': comments
#                 }
#             print("_______")
#             print("cleaned_data*********",cleaned_data)
#             data = {
#                 'ms_id': MSID,
#                 'ms_payload':cleaned_data
#             }
#             print("===============",cleaned_data)
#             print("===============data",data)


#             # json_data = json.dumps(data)
#             print("json_data______________",data)
#             response = call_post_method_with_token_v2(BASEURL, ENDPOINT, data, token)
#             print("===============response",response)

#             if response['status_code'] == 0:
#                 messages.info(request, "Leave request updated successfully!")
#                 return redirect('leaveapproval_list')
#             else:
#                 messages.error(request, "Failed to update leave request.")


#         context = {
#             "form": form,
#             "screen_name": 'LeaveApproval',
#             'leaveapproval': 'active',
#             'leaveapproval_show': 'show'
#         }
#         return redirect("leaveapproval_list")

    # except Exception as error:
    #     return render(request, '500.html', {'error': error})



@custom_login_required
def leaveapproval_list(request):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('view leaverequest for approval')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form}
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        print("record(((((())))))",record)

        obj=record['obj']
        print("&&&&&&&&&&obj",obj)
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])
        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        print('self_authorized',self_authorized)
        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'LeaveApproval', 'leaveapproval': 'active', 'leaveapproval_show': 'show'}
        template_name = 'leaveapproval_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaveapproval_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa leaveapproval')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'LeaveApproval',
            "leaveapproval_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view leaverequest')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_request_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            approved_by_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveApproval',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leaveapproval_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data LeaveApproval')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leaveapproval_list')
            
            form = LeaveApprovalLiveForm(request.POST, inintial=master_view['leaveapproval'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveApproval'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'LeaveApproval', 'leaveapproval': 'active', 'leaveapproval_show': 'show'
                }
                template_name = 'leaveapproval_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveApprovalTempPAForm(initial=master_view['LeaveApproval'])
            form = LeaveApprovalLiveForm(
                initial={**master_view['leaveapproval'],"leave_request":master_view["leaveapproval"]["leave_request"]	if	master_view["leaveapproval"]["leave_request"]	else	None,"approved_by":master_view["leaveapproval"]["approved_by"]	if	master_view["leaveapproval"]["approved_by"]	else	None},
                leave_request_choice=leave_request_records,approved_by_choice=approved_by_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveApproval',
            "pa": True, 'leaveapproval': 'active', 'leaveapproval_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leaveapproval_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaveapproval_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view leaverequest')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_request_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            approved_by_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'LeaveApproval'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leaveapproval_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leaveapproval_list')
        

        MSID= get_service_plan('view leaveapproval tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leaveapproval_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view leaveapproval live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "leaveapproval_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update leaveapproval temp')
            if MSID is None:
                print('MISID not found')
            form = LeaveApprovalLiveUpdateForm(request.POST,leave_request_choice=leave_request_records,approved_by_choice=approved_by_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('leaveapproval_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = LeaveApprovalLiveUpdateForm(initial=master_type_live,leave_request_choice=leave_request_records,approved_by_choice=approved_by_records)
            if master_type_temp and master_type_live:
                form = LeaveApprovalLiveUpdateForm(initial=master_type_temp,leave_request_choice=leave_request_records,approved_by_choice=approved_by_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'LeaveApproval', 'leaveapproval': 'active', 'leaveapproval_show': 'show'
            }
            template_name = 'leaveapproval_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaveapproval_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view leaverequest')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_request_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            approved_by_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view leaveapproval single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = LeaveApprovalLiveForm(initial=record)  

        if record:
            form = LeaveApprovalLiveForm(initial=record,leave_request_choice=leave_request_records,approved_by_choice=approved_by_records)
        else:
            form = LeaveApprovalLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'LeaveApproval', 'leaveapproval': 'active', 'leaveapproval_show': 'show'
        }
        template_name = 'leaveapproval_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def leaveapproval_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'LeaveApproval'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('leaveapproval_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('leaveapproval_list')
        
       
        MSID = get_service_plan('view leaverequest')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            leave_request_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            approved_by_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete leaveapproval')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'LeaveApproval',
            "leaveapproval_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('leaveapproval_list')
        if workflow_authorize is True:
            return redirect('leaveapproval_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveApproval'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('leaveapproval_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete LeaveApproval')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('leaveapproval_list')
            
            form = LeaveApprovalLiveForm(request.POST, inintial=record['LeaveApproval'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'LeaveApproval'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('leaveapproval_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'leaveapproval_create.html'
                return render(request, template_name, context)
        else:
            #form = LeaveApprovalTempPAForm(initial=record)
            form = LeaveApprovalLiveForm(
                initial={**record['LeaveApproval'],},
                leave_request_choice=leave_request_records,approved_by_choice=approved_by_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'LeaveApproval',
            'data':record,
            "pa": True, 'leaveapproval': 'active', 'leaveapproval_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'leaveapproval_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def leaveapproval_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing LeaveApproval entry and move it to the live table.
    Retrieves the entry from LeaveApprovalTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to LeaveApprovalLive
    and an optional history record is created in LeaveApprovalHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the LeaveApproval entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'LeaveApproval'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('leaveapproval_list') 
            return redirect('leaveapproval_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'leaveapproval_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def trainingenrollment_create(request):
    # try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingschedule')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_schedule_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view staff')
        print("msid******",MSID)
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        form=TrainingEnrollmentLiveForm(training_schedule_choice=training_schedule_records,staff_choice=staff_records)
        
        if request.method == 'POST':
            form = TrainingEnrollmentLiveForm(request.POST,files = request.FILES,training_schedule_choice=training_schedule_records,staff_choice=staff_records)
            # temp_form = TrainingEnrollmentTempForm(request.POST,files = request.FILES,training_schedule_choice=training_schedule_records,staff_choice=staff_records)
            if form.is_valid() :
                MSID= get_service_plan('create trainingenrollment')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'TrainingEnrollment', 'trainingenrollment': 'active', 'trainingenrollment_show': 'show'
        }
        template_name = 'trainingenrollment_create.html'
        return render(request, template_name, context)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def trainingenrollment_list(request):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('view trainingenrollment')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        print('===reocrd===',record)
        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingEnrollment', 'trainingenrollment': 'active', 'trainingenrollment_show': 'show'
        }
        template_name = 'trainingenrollment_list.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingenrollment_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa trainingenrollment')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TrainingEnrollment',
            "trainingenrollment_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]

        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view trainingschedule')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_schedule_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEnrollment',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingenrollment_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TrainingEnrollment')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingenrollment_list')
            
            form = TrainingEnrollmentLiveForm(request.POST, inintial=master_view['trainingenrollment'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEnrollment'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TrainingEnrollment', 'trainingenrollment': 'active', 'trainingenrollment_show': 'show'
                }
                template_name = 'trainingenrollment_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingEnrollmentTempPAForm(initial=master_view['TrainingEnrollment'])
            form = TrainingEnrollmentLiveForm(
                initial={**master_view['trainingenrollment'],"training_schedule":master_view["trainingenrollment"]["training_schedule"]	if	master_view["trainingenrollment"]["training_schedule"]	else	None,"staff":master_view["trainingenrollment"]["staff"]	if	master_view["trainingenrollment"]["staff"]	else	None},
                training_schedule_choice=training_schedule_records,staff_choice=staff_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingEnrollment',
            "pa": True, 'trainingenrollment': 'active', 'trainingenrollment_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingenrollment_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingenrollment_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingschedule')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_schedule_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TrainingEnrollment'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingenrollment_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingenrollment_list')
        

        MSID= get_service_plan('view trainingenrollment tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingenrollment_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view trainingenrollment live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingenrollment_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update trainingenrollment temp')
            if MSID is None:
                print('MISID not found')
            form = TrainingEnrollmentLiveUpdateForm(request.POST,training_schedule_choice=training_schedule_records,staff_choice=staff_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('trainingenrollment_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TrainingEnrollmentLiveUpdateForm(initial=master_type_live,training_schedule_choice=training_schedule_records,staff_choice=staff_records)
            if master_type_temp and master_type_live:
                form = TrainingEnrollmentLiveUpdateForm(initial=master_type_temp,training_schedule_choice=training_schedule_records,staff_choice=staff_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TrainingEnrollment', 'trainingenrollment': 'active', 'trainingenrollment_show': 'show'
            }
            template_name = 'trainingenrollment_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingenrollment_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingschedule')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_schedule_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view trainingenrollment single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TrainingEnrollmentLiveForm(initial=record)  

        if record:
            form = TrainingEnrollmentLiveForm(initial=record,training_schedule_choice=training_schedule_records,staff_choice=staff_records)
        else:
            form = TrainingEnrollmentLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TrainingEnrollment', 'trainingenrollment': 'active', 'trainingenrollment_show': 'show'
        }
        template_name = 'trainingenrollment_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingenrollment_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TrainingEnrollment'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingenrollment_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingenrollment_list')
        
       
        MSID = get_service_plan('view trainingschedule')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_schedule_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('view staff')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            staff_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete trainingenrollment')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TrainingEnrollment',
            "trainingenrollment_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('trainingenrollment_list')
        if workflow_authorize is True:
            return redirect('trainingenrollment_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEnrollment'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingenrollment_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TrainingEnrollment')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingenrollment_list')
            
            form = TrainingEnrollmentLiveForm(request.POST, inintial=record['TrainingEnrollment'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEnrollment'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingenrollment_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'trainingenrollment_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingEnrollmentTempPAForm(initial=record)
            form = TrainingEnrollmentLiveForm(
                initial={**record['TrainingEnrollment'],},
                training_schedule_choice=training_schedule_records,staff_choice=staff_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingEnrollment',
            'data':record,
            "pa": True, 'trainingenrollment': 'active', 'trainingenrollment_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingenrollment_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def trainingenrollment_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TrainingEnrollment entry and move it to the live table.
    Retrieves the entry from TrainingEnrollmentTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TrainingEnrollmentLive
    and an optional history record is created in TrainingEnrollmentHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TrainingEnrollment entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TrainingEnrollment'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingenrollment_list') 
            return redirect('trainingenrollment_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'trainingenrollment_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

@custom_login_required
def trainingevaluation_create(request,code):
    try:
        token = request.session['user_token']
        form = TrainingEvaluationForm()
        print("************")
        MSID = get_service_plan('view trainingenrollment')
        print("msid******",MSID)
        if MSID is None:
            print('MSID not found')
        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
        # Check if the response contains data
        if 'data' in response:
            training_enrollment_records = response['data']
        else:
            print('Data not found in response')
        print('=====',training_enrollment_records)
        form=TrainingEvaluationLiveForm(training_enrollment_choice=training_enrollment_records)
        print("form**********",form)
        
        if request.method == 'POST':
            form = TrainingEvaluationLiveForm(request.POST,files = request.FILES,training_enrollment_choice=training_enrollment_records)
            # temp_form = TrainingEvaluationTempForm(request.POST,files = request.FILES,training_enrollment_choice=training_enrollment_records)
            print("***********************kkkkk")
            if form.is_valid() :
                MSID= get_service_plan('create trainingevaluation')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                if cleaned_data['evaluation_date'] is not None:           
                                    cleaned_data['evaluation_date'] = cleaned_data['evaluation_date'].strftime('%Y-%m-%d')

                files, cleaned_data = image_filescreate(cleaned_data)

                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data
                } 
               
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect(request,'trainingevaluation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors)
        
        context = {
            "form": form,
            "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
        }
        template_name = 'trainingstaffevalution.html'
        return render(request, template_name, context)

    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingevaluation_list(request):
    # try:

        token = request.session['user_token']

        # MSID= get_service_plan('view trainingevaluation')
        MSID= get_service_plan('view trainingevaluations')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        print('===record====',record)
        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
        print('===object----',obj)
        print('===obj_pa----',obj_pa)
        print('===obj_wait_auth----',obj_wait_auth)
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
        }
        template_name = 'trainingevalutions_list.html'
        return render(request, template_name, context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})

import ast
@custom_login_required
def trainingreview_list(request,code,id):
    # try:

        token = request.session['user_token']
        print('***********EEEEEEEEEEEEEE',code)

        # Convert the string to an actual list using ast.literal_eval
        code_list = ast.literal_eval(code)
        # Now you can access each element by index
        print("Code list:", code_list)
        # MSID= get_service_plan('view trainingevaluation')
        MSID= get_service_plan('view trainingreviewlist')
        print("JJJJJJJJJJJJJJJJJJ",MSID)
        if MSID is None:
            print('MISID not found')
        payload_form = { 
             'code':code_list,
             'program':id     
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        print("KKKKKKKKdata",data)
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        print('-----response----',response)
        record = response['data'][0]
        print('====record====',record)
        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False

        print('self_authorized',self_authorized)

        context = {
            'code':code,
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
        }
        template_name = 'trainingreview_list.html'
        return render(request, template_name, context)


@custom_login_required
def trainingstaffevaluation(request,code):
    # try:

        token = request.session['user_token']
        print("-----------------------",code)
        # MSID= get_service_plan('view trainingevaluation')
        if request.method == 'POST':
            staff=request.POST.get('staff_name')
            print("staff",staff)
            evaluation_date=request.POST.get('evaluation_date')
            print("evaluation_date",evaluation_date)
            feedback=request.POST.get('feedback')
            print("feedback",feedback)
            rating=request.POST.get('rating')
            print("rating",rating)
            MSID= get_service_plan('create trainingevaluation')
            if MSID is None:
                    print('MISID not found')
            cleaned_data={
                'staff':staff,
                'evaluation_date':evaluation_date,
                'feedback':feedback,
                'rating':rating,
            }
            # files, cleaned_data = image_filescreate(cleaned_data)
            print("cleaned_data",cleaned_data)
            data = {
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                } 
            print("data",data)
            json_data = json.dumps(data)
            print("json_data",json_data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files=None)
            if response['status_code'] ==  0:    
                print("ppppppp",response)              
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingstaffevalution',code=code)
            else:
                print("elseeeeeeee",response)              
                messages.info(request, "Oops..! Application Failed to Submitted..")
        else:
            MSID= get_service_plan('view get trainingstaffevaluation')
            if MSID is None:
                print('MISID not found')
            payload_form = {
                'staff_code':code     
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            print("json_data******",json_data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            print("response**********",response)
            # record = response['data'][0]
            record = response['data']
            print("record**********",record)

            obj=None
            print("obj****",obj)
            # for data in obj:
            #      print("**data**",data.training_schedule)
            context = {
                'obj': record,'app_name':APP_NAME,'code':code ,
                "screen_name": 'TrainingEvaluation', 'trainingstaffevalution': 'active', 'trainingstaffevalution_show': 'show'
            }
            return render(request,"trainingstaffevalution.html",context)

@custom_login_required
def trainingevaluation_pa(request, pk):
    try:

        token = request.session['user_token']

        MSID= get_service_plan('pa trainingevaluation')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            'model_name':'TrainingEvaluation',
            "trainingevaluation_id":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        master_view = response['data'][0]
        print('===master view===',master_view)
        work_flow_type=master_view['workflow_data']['workflow_type']


        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']

       
        MSID = get_service_plan('view trainingenrollment')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_enrollment_records = response['data']
        else:
            print('Data not found in response')

        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')

            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEvaluation',
                    'work_flow_type':work_flow_type
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingevaluation_list')
     
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data TrainingEvaluation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":master_view['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingevaluation_list')
            
            form = TrainingEvaluationPALiveForm(request.POST, inintial=master_view['trainingevaluation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEvaluation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
                }
                template_name = 'trainingevaluation_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingEvaluationTempPAForm(initial=master_view['TrainingEvaluation'])
            form = TrainingEvaluationPALiveForm(
                initial={**master_view['trainingevaluation'],},
               # training_enrollment_choice=training_enrollment_records # Ensure list is passed
            )

        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingEvaluation',
            "pa": True, 'trainingevaluation': 'active', 'trainingevaluation_show': 'show',
            'is_same_user_authorized': master_view['workflow_data']['same_user_authorized'],'is_send_to_authorize':master_view['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingevaluation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingevaluation_update(request, code):
    try:

        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingenrollment')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_enrollment_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
             'code':code,
             'app_name':APP_NAME,
             'model_name':'TrainingEvaluation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingevaluation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingevaluation_list')
        

        MSID= get_service_plan('view trainingevaluation tempdata')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingevaluation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
 
        if response['status_code'] ==  0:         
            master_type_temp = response['data'][0]
        else:
            messages.info(request, "Error in maker checker validation")
            print('Error in maker checker validation', )
            master_type_temp=[]
 
        MSID= get_service_plan('view trainingevaluation live')
        if MSID is None:
            print('MISID not found')
        payload_form = {
            "trainingevaluation_id":code
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
    
        master_type_live = response['data'][0]
        

        if request.method == 'POST':
            
            MSID= get_service_plan('update trainingevaluation temp')
            if MSID is None:
                print('MISID not found')
            form = TrainingEvaluationLiveUpdateForm(request.POST,training_enrollment_choice=training_enrollment_records)
            if form.is_valid():
                cleaned_data = form.cleaned_data          
                cleaned_data['code']=code
                if cleaned_data['evaluation_date'] is not None:           
                                    cleaned_data['evaluation_date'] = cleaned_data['evaluation_date'].strftime('%Y-%m-%d')
                data={
                    'ms_id':MSID,
                    'ms_payload':cleaned_data
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] == 0:
                    return redirect('trainingevaluation_list')
                else:
                    print('error i get',response['status_code'])
                    return render(request,'500.html',{'error':response['status_code']})  
            else:
                print(form.errors)
                return render(request,'500.html',{'error':form.errors})

        else:
            if master_type_live:
                form = TrainingEvaluationLiveUpdateForm(initial=master_type_live,training_enrollment_choice=training_enrollment_records)
            if master_type_temp and master_type_live:
                form = TrainingEvaluationLiveUpdateForm(initial=master_type_temp,training_enrollment_choice=training_enrollment_records)

            context = {
                "message": "Update the details as needed.",
                "form": form,
                "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
            }
            template_name = 'trainingevaluation_update.html'
            return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingevaluation_view(request, pk):
    try:
        token = request.session['user_token']
       
        MSID = get_service_plan('view trainingenrollment')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_enrollment_records = response['data']
        else:
            print('Data not found in response')
        MSID= get_service_plan('view trainingevaluation single')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            "code":pk
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        #form = TrainingEvaluationLiveForm(initial=record)  

        if record:
            form = TrainingEvaluationLiveForm(initial=record,training_enrollment_choice=training_enrollment_records)
        else:
            form = TrainingEvaluationLiveForm()
      
        context = {
            "message": "Update the details as needed.",
            "form": form,'view':True,
            "screen_name": 'TrainingEvaluation', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
        }
        template_name = 'trainingevaluation_view.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


@custom_login_required
def trainingevaluation_delete(request, pk):
    try:
        token = request.session['user_token']
        MSID= get_service_plan('have permission')
        if MSID is None:
            print('MISID not found')
        payload_form = {   
            'code':pk,
            'app_name':APP_NAME,
            'model_name':'TrainingEvaluation'
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        if response['status_code'] ==  1:   
            messages.success(request, 'Success')
            return redirect('trainingevaluation_list')
        data=response['data'][0] 
        if data == False: 
            messages.success(request, 'Successfully')
            return redirect('trainingevaluation_list')
        
       
        MSID = get_service_plan('view trainingenrollment')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            training_enrollment_records = response['data']
        else:
            print('Data not found in response')

        MSID= get_service_plan('delete trainingevaluation')
        if MSID is None:
            print('MISID not found') 
        payload_form = {
            'model_name':'TrainingEvaluation',
            "trainingevaluation_id":pk       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]
        self_authorize=record['workflow_data']['self_authorized']
        workflow_authorize=record['workflow_data']['workflow_authorize']
        if self_authorize is True:
            return redirect('trainingevaluation_list')
        if workflow_authorize is True:
            return redirect('trainingevaluation_list')

        MSID= get_service_plan('get user')
        if MSID is None:
                print('MISID not found')
        payload_form = {
            
        }    
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        user_data = response['data']
        if request.method == 'POST':
            send_to_authorized = request.POST.get('send_to_authorized')
            approval_user_id = request.POST.get('user_id')
            authorize_btn = request.POST.get('authorize')
            if authorize_btn == 'authorize':
                MSID= get_service_plan('authorize data for delete')
                if MSID is None:
                    print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEvaluation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
                    return redirect('trainingevaluation_list')
                
            if send_to_authorized == 's2a':
                MSID= get_service_plan('authorize request data delete TrainingEvaluation')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "table_name":record['table_data']['id'],
                    "pk":pk,
                    "approval_user_id":approval_user_id
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Not Sent To authorization")
                    return redirect('trainingevaluation_list')
            
            form = TrainingEvaluationLiveForm(request.POST, inintial=record['TrainingEvaluation'])
            if form.is_valid():

                MSID= get_service_plan('check with data')
                if MSID is None:
                        print('MISID not found')
                payload_form = {
                    "pk":pk,
                    'app_name':APP_NAME,
                    'model_name':'TrainingEvaluation'
                }    
                data={
                    'ms_id':MSID,
                    'ms_payload':payload_form
                }
                json_data = json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                

                if response['status_code'] ==  0:                  
                    messages.info(request, "Sent for authorization")
                    return redirect('trainingevaluation_list')
                else:
                    messages.info(request, "Error in maker checker validation")
                    print('Error in maker checker validation', )

                context = {
                    "message": 'You did not have access to approve this record',
                    "screen_name": 'country', 'country': 'active', 'country_show': 'show'
                }
                template_name = 'trainingevaluation_create.html'
                return render(request, template_name, context)
        else:
            #form = TrainingEvaluationTempPAForm(initial=record)
            form = TrainingEvaluationLiveForm(
                initial={**record['TrainingEvaluation'],},
                training_enrollment_choice=training_enrollment_records # Ensure list is passed
            )
      
        context = {
            "message": "Update the details as needed.",
            "form": form, 'user_record': user_data,
            "screen_name": 'TrainingEvaluation',
            'data':record,
            "pa": True, 'trainingevaluation': 'active', 'trainingevaluation_show': 'show',
            'is_same_user_authorized': record['workflow_data']['same_user_authorized'],'is_send_to_authorize':record['workflow_data']['send_to_authorized'], 'code': pk,
        }
        print('context ', context)
        template_name = 'trainingevaluation_delete.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})

            
@custom_login_required
def trainingevaluation_authorize_request(request, code, pk ,workflow_type):
    """
    Processes a request to update an existing TrainingEvaluation entry and move it to the live table.
    Retrieves the entry from TrainingEvaluationTemp by primary key and processes form submission
    to update it. On successful form submission, the record is moved to TrainingEvaluationLive
    and an optional history record is created in TrainingEvaluationHistory.

    Args:
        request: The HTTP request object.
        pk (int): The primary key of the TrainingEvaluation entry to be processed.

    Returns:
        HTTPResponse: Redirects to the member category list on successful update,
                      or re-renders the form with current data for editing.
    """
    try:

        token = request.session['user_token']
        id=pk
        request.session['pk_ar'] = str(pk)

        MSID= get_service_plan('auth request data with obj')
        if MSID is None:
                print('MISID not found')
        payload_form = {    
            'pk':pk,
            'app_name':APP_NAME
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data'][0]
      
        record_details=data['record_details']
        table_name=data['record_id']['table_name']
       
        record_data=data['record_id']
        record_id=record_data['record_id']

        if request.method == 'POST':
            pk = request.POST.get('code')

            MSID= get_service_plan('get record various models by pk data')
            if MSID is None:
                    print('MISID not found')
            payload_form = {
                'pk':pk,
                'id':id,
                'app_name':APP_NAME,
                'model_name':'TrainingEvaluation'
            }
            data={
                'ms_id':MSID,
                'ms_payload':payload_form
            }
            json_data = json.dumps(data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            move_temp_live = response['data']
            # record_id=move_temp_live['record_id']
            # table_name=move_temp_live['table_name']
            print('move_temp_live',move_temp_live)
            if response['status_code'] == 0:
                messages.info(request, "Well Done..! Application Submitted..")
                return redirect('trainingevaluation_list') 
            return redirect('trainingevaluation_list')
        
        context = {
            'record_details': record_details,
            'is_for_authorize': True,
            'pk': pk,
            'table_name': table_name,
            'record_id': record_id
        }

        template_name = 'trainingevaluation_create.html'
        return render(request, template_name, context)
    except Exception as error:
        return render(request,'500.html',{'error':error})



def candidate_list_interview(request,pk=None):
    # try:
    
        token = request.session['user_token']
    
        #---------------------------------#
        # for view data job_position
        MSID = get_service_plan('job position view')
        print('MSID',MSID)
        if MSID is None:
            print('MISID not found')
        payload_form = {
        
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data']
        print('record',record)
    
        context={
            'record_job':record,
        }
        return render(request,'canditate_list_interview.html',context)
    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


def candidate_lists_inter(request,pk):
    try:
        token = request.session['user_token']
        #-----------------------------------#
        # for view data candidates
        MSID = get_service_plan('candidate list')
        print('MSID',MSID)
        if MSID is None:
            print('MISID not found')
        print('PK ',pk)
        payload_form = {
        'job_position_id':pk
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        print('data ',data)
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data']
        print('record====================================',record)   
        context={
            'record_candidate':record,
        }
        print('templates......')
        return render(request,'list_of_candidates.html',context)

    except Exception as error:
        return render(request,'500.html',{'error':error})



def interview_candidate_list(request,pk=None):
    try:
        token = request.session['user_token']
        
        #----------------------------------------#
        # for view data job_position
        MSID = get_service_plan('job position view')
        print('MSID',MSID)
        if MSID is None:
            print('MISID not found')
        payload_form = {
        
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data']
        print('record',record)

    
        context={
            'record_job':record,
        }
        return render(request,'interview_dept.html',context)
    except Exception as error:
        return render(request,'500.html',{'error':error})


def interview_candidate_lists(request,pk):
    try:

        token = request.session['user_token']
        #-----------------------------------------#
        # for view data candidates
        MSID = get_service_plan('candidate list')
        print('MSID',MSID)
        if MSID is None:
            print('MISID not found')
        print('PK ',pk)
        payload_form = {
        'job_position_id':pk
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        print('data ',data)
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data']
        print('record=============>>>>>>>>>>>>>>>>>>>>>>>>>',record)   
        context={
            'record_candidate':record,
        }
        print('templates......')
        return render(request,'interview_candidate_lists.html',context)
    except Exception as error:
        return render(request,'500.html',{'error':error})
    
#----------------------------------------------------------------------------------------------#

#interview decitions


# def interview_desision(request,pk):
    # try:
        
        # token = request.session['user_token']
        
        # form = InterviewLiveForm()
        # #---------------------------------#
        #     # for view data user
        # MSID = get_service_plan('user view')
        # print('MSID',MSID)
        # if MSID is None:
        #     print('MISID not found')
        # payload_form = {
        
        # }
        # data={
        #     'ms_id':MSID,
        #     'ms_payload':payload_form
        # }
        # json_data = json.dumps(data)
        # response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        # record4 = response['data']
        # print('record',record4)

        
        # #---------------------------------------#
        # # for view data 
        # MSID = get_service_plan('candidate view')
        # print('MSID',MSID)
        # if MSID is None:
        #     print('MISID not found')
        # payload_form = {
        # 'candidate_id':pk
        # }
        # data={
        #     'ms_id':MSID,
        #     'ms_payload':payload_form
        # }
        # json_data = json.dumps(data)
        # response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        # record = response['data']
        # candidate_id=record['code']
        # print(candidate_id)
        # candidate_name=record['first_name']
        # print('candate====',candidate_name)
        # #--------------------------------------#
        # # for adding staff
        
        # form = InterviewLiveForm(initial=record)
        # if request.method == "POST":
        #     form = InterviewLiveForm(request.POST)
        #     if form.is_valid():
        #         MSID= get_service_plan('interview desision')
        #         if MSID is None:
        #             print('MISID not found')      
        #         cleaned_data = form.cleaned_data 
        #         print('cleaned_data',cleaned_data)
        #         cleaned_data['candidate_id']=candidate_id
        #         data={
        #             'ms_id':MSID,
        #             'ms_payload':cleaned_data
        #         } 
        #         json_data = json.dumps(data,cls=DateTimeEncoder)
        #         response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        #         print('response========>>>>>>>>>>>>>>>>>>>>>>>>>>>>',response)
        #         if response['status_code']==1:
        #              messages.error(request, response['data'])
        #         else:
        #             messages.info(request, response['data'])
        #         return redirect('interview_candidate_list')
        #     else:
        #         print(form.errors)
        # context={
        #     'form':form,'record':record,'candidate_id':candidate_id,'user':record4
        # }
        # return render(request,'interview_decisions.html',context)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


@custom_login_required
def interview_desision(request,pk):
    # try:
        print("pk",pk)
        token = request.session['user_token']
       
        MSID = get_service_plan('view candidate')
        if MSID is None:
            print('MSID not found')

        data = {
            'ms_id': MSID,
            'ms_payload': {}
        }

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            candidate_records = response['data']
        else:
            print('Data not found in response')
       
        MSID = get_service_plan('get user')
        if MSID is None:
            print('MSID not found')

        data = {
             
            'ms_id': MSID,
            'ms_payload': {}
        }

        print("data************",data)

        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)

        # Check if the response contains data
        if 'data' in response:
            interviewer_name_records = response['data']
        else:
            print('Data not found in response')
        form=InterviewdesisionLiveForm()
        
        if request.method == 'POST':
            form = InterviewdesisionLiveForm(request.POST,files = request.FILES,)
            # temp_form = InterviewTempForm(request.POST,files = request.FILES,candidate_choice=candidate_records,interviewer_name_choice=interviewer_name_records)
            if form.is_valid() :
                MSID= get_service_plan('interview desision')
                if MSID is None:
                    print('MISID not found')
                  
                cleaned_data = form.cleaned_data
                # if cleaned_data['interview_date'] is not None:                
                #                     cleaned_data['interview_date'] = cleaned_data['interview_date'].strftime('%Y-%m-%d %H:%M:%S')
                # print("pk",pk)
                files, cleaned_data = image_filescreate(cleaned_data)
                cleaned_data['candidate'] = pk
                data = {
                    'ms_id':MSID,
                    'ms_payload':json.dumps(cleaned_data) if files else cleaned_data,
                } 
                print("gsdgsgd",data) 
                json_data = data if files else json.dumps(data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token,files)

                if response['status_code'] ==  0:                  
                    messages.info(request, "Well Done..! Application Submitted..")
                    return redirect('interview_candidate_list')
                else:
                    messages.info(request, "Oops..! Application Failed to Submitted..")
            else:
                print('errorss',form.errors) 
    
        context = {
            "form": form,
            "screen_name": 'Interview', 'interview': 'active', 'interview_show': 'show'
        }
        print("contextttttt")
        template_name = 'interview_create.html'
        return render(request, template_name, context)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})




class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, datetime.date)):
            return obj.isoformat()
        return super().default(obj)


        
def get_leave_balance(request):
    try:
        
        token = request.session['user_token']
        staff_id = request.GET.get('staff_id')
        print('staff_id',staff_id)
        print('staff_id',request.POST)
        #-----------------view for leave leave request-------------------#
        MSID = get_service_plan('get leave balance')
        print('MSID',MSID)
        if MSID is None:
            print('MISID not found')
        payload_form = {
            'staff_id':staff_id
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        data = response['data']
        print('leave_request',data)
      
        return JsonResponse(data, safe=False)
    except Exception as error:
        return render(request,'500.html',{'error':error})
    


def get_staff_by_code(request,pk):
    try:
        token = request.session.get('user_token')
        form = TrainingEvaluationForm()
        
        # For data view
        MSID = get_service_plan('get training enrollment')
        if MSID is None:
            messages.error(request, 'MSID not found')
        payload_form = {

        }
        data = {
            'ms_id': MSID,
            'ms_payload': payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
        type = response['data']
        
        # Insert logic
        if request.method == "POST":
            token = request.session.get('user_token')
            form = TrainingEvaluationForm(request.POST)

            if form.is_valid():
                MSID = get_service_plan('create training evaluation')
                if MSID is None:
                    messages.error(request, 'MSID not found')
                    return redirect('trainingscheduleshow')

                cleaned_data = form.cleaned_data 
                evaluation_date= datetime.strftime(cleaned_data["evaluation_date"],'%Y-%m-%d')
                cleaned_data["evaluation_date"]=evaluation_date
                data = {
                    'ms_id': MSID,
                    'ms_payload': cleaned_data
                } 
                json_data = json.dumps(data, cls=DateEncoder)
                response = call_post_method_with_token_v2(BASEURL, ENDPOINT, json_data, token)
                
                if response['status_code'] == 1:
                    messages.error(request, response['data'])
                    return redirect(f'/HR/trainingenrollmentlist/{pk}/')
                else:
                    messages.success(request, 'Reviewed Successfully')
                    return redirect(f'/HR/trainingenrollmentlist/{pk}/')
            else:
                messages.error(request, 'Form validation failed: ' + str(form.errors))
        
        return render(request, 'HR/trainingmanagement/trainingenrollmentlist.html', {'form': form})
    except Exception as error:
        return render(request,'500.html',{'error':error})



@custom_login_required
def training_review_view(request):
    # try:

        token = request.session['user_token']

        # MSID= get_service_plan('view trainingevaluation')
        MSID= get_service_plan('view trainingevaluations')
        if MSID is None:
            print('MISID not found')
        payload_form = {       
        }
        data={
            'ms_id':MSID,
            'ms_payload':payload_form
        }
        json_data = json.dumps(data)
        response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
        record = response['data'][0]

        obj=record['obj']
        obj_pa=record['obj_pa']
        obj_wait_auth=record['auth_request']
  
        work_flow=record['work_flow']
        pa_count=len(obj_pa)
        auth_count=len(obj_wait_auth)
        total_count = pa_count + auth_count
        self_authorize=[]
        for data in work_flow:
            self_authorize.append(data['self_authorized'])

        if all(self_authorize):
            self_authorized=True
        else:
            self_authorized=False
        
        print('self_authorized',self_authorized)

        context = {
            'obj': obj,'app_name':APP_NAME,
            'obj_pa': obj_pa if obj_pa else None,
            'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
            'work_flow':work_flow if work_flow else None,
            'self_authorized':self_authorized,
            'pa_count':pa_count,
            'auth_count':auth_count,
            'total_count':total_count,
            "screen_name": 'Training Review', 'trainingevaluation': 'active', 'trainingevaluation_show': 'show'
        }
    
        template_name = 'training_review_view.html'
        return render(request, template_name, context)



# @custom_login_required
# def training_feedback_view(request,code):
#     # try:

#         token = request.session['user_token']
#         form = TrainingEvaluationForm()
        
#         # MSID= get_service_plan('view trainingevaluation')
#         MSID= get_service_plan('view training feedback')
#         if MSID is None:
#             print('MISID not found')
#         payload_form = {     
#              'staff_code':code   
#         }
#         data={
#             'ms_id':MSID,
#             'ms_payload':payload_form
#         }
#         json_data = json.dumps(data)
#         response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
#         record = response['data'][0]

#         obj=record['obj']
#         obj_pa=record['obj_pa']
#         obj_wait_auth=record['auth_request']
  
#         work_flow=record['work_flow']
#         pa_count=len(obj_pa)
#         auth_count=len(obj_wait_auth)
#         total_count = pa_count + auth_count
#         self_authorize=[]
#         for data in work_flow:
#             self_authorize.append(data['self_authorized'])

#         if all(self_authorize):
#             self_authorized=True
#         else:
#             self_authorized=False
        
#         print('self_authorized',self_authorized)

#         context = {
#             'obj': obj,'app_name':APP_NAME,
#             'obj_pa': obj_pa if obj_pa else None,
#             'obj_wait_auth': obj_wait_auth if obj_wait_auth else None,
#             'work_flow':work_flow if work_flow else None,
#             'self_authorized':self_authorized,
#             'pa_count':pa_count,
#             'auth_count':auth_count,
#             'total_count':total_count,
#             "screen_name": 'TrainingFeedback', 'trainingfeedback': 'active', 'trainingfeedback_show: 'show'
#         }
#         template_name = 'trainingevalution_list.html'
#         return render(request, template_name, context)
#     # except Exception as error:
#     #     return render(request,'500.html',{'error':error})


def attendance_record(request): 
    try:
         token = request.session['user_token']
         if request.method== "POST":
           
            date = request.POST.get('date')
            print("datexxxxxx=====", date)
            # date_dt = datetime.strftime(date, "%Y-%m-%d")
            MSID = get_service_plan('view attendance record')
            if MSID is None:
                 print('MISID not found')
            payload_form = {
                "date": date ,
            }
            data={
                 'ms_id':MSID,
                'ms_payload':payload_form
            }

            json_data = json.dumps(data)
            print("data=====", json_data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            print("response=====",response)
            if response['status_code']==1:
                messages.error(request,response['data'] )
            else:
                records = response['data']
            return render(request, "attendance_report.html", context={"obj": records})

         return render(request, "attendance_report.html", )
    except Exception as error:
        return render(request,'500.html',{'error':error})



@custom_login_required
def checkin(request,code):
    # try:
        token = request.session['user_token']
        check_in = request.POST.get('checkin')
        check_out = request.POST.get('checkout')
        
       
        
        if request.POST.get('checkin'):
            if request.method == 'POST':
                status_level = request.POST.get('status_level')
                MSID = get_service_plan('create attendancerecord')
                if MSID is None:
                    print('MISID not found')
                # date= datetime.datetime.now().date()
                date= datetime.now().date()
                date_dt= datetime.strftime(date, "%Y-%m-%d")
                print("dateeeeeeeeee", date_dt)
                
                time = datetime.now().time()
                time_str = time.strftime("%H:%M:%S")
                print("time===========", time_str)

                # time_str = time.

                payload_form = {
                "staff":code,
                "date":date_dt ,
                "status_level":status_level,
                "check_in_time":time_str
                }
                data={
                'ms_id':MSID,
                'ms_payload':payload_form
                }

                json_data = json.dumps(data)
                print("data=====xxxxxx", json_data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                print("response=====xxxxxxxx",response)
                if response['status_code']==1:
                    messages.error(request,response['data'] )
                else:
                    records = response['data'] 
                return redirect('attendancerecord_list')
        elif request.POST.get('checkout'):
            MSID = get_service_plan('update attendancerecord temp')
            if MSID is None:
                print('MISID not found')
            print("checkouttttttt=======")
            time = datetime.now().time()
            time_str = time.strftime("%H:%M:%S")

            payload_form = {
                "staff_id":code,
                "check_out_time":time_str,
            }
            data={
            'ms_id':MSID,
            'ms_payload':payload_form
                }

            json_data = json.dumps(data)
            print("data=====", json_data)
            response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
            print("response=====",response)
            if response['status_code']==1:
                messages.error(request,response['data'])
            else:
                records = response['data']
            return redirect('attendancerecord_list')
        
        else:
            if request.method == 'POST':
                status_level = request.POST.get('status_level')
                MSID = get_service_plan('create attendancerecord')
                if MSID is None:
                    print('MISID not found')
                print("else=================")

                date= datetime.datetime.now().date()
                date_dt= datetime.datetime.strftime(date, "%Y-%m-%d")
                print("dateeeeeeeeee", date_dt)
                
                time = datetime.datetime.now().time()
                time_str = time.strftime("%H:%M:%S")
                payload_form = {
                "staff":code,
                "date" : date_dt ,
                "status_level": status_level,
                
                    }
                data={
                    'ms_id':MSID,
                'ms_payload':payload_form
                        }

                json_data = json.dumps(data)
                print("data=====", json_data)
                response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
                print("response=====",response)
                if response['status_code']==1:
                    messages.error(request,response['data'] )
                else:
                    records = response['data']
                return redirect('attendancerecord_list')
            
        template_name = 'checkin.html'
        return render(request, template_name)

    # except Exception as error:
    #     return render(request,'500.html',{'error':error})


# # def avbalanace(request,staff,leave_type): 
# def avbalanace(request,leave_type): 
#     try:
#         # staff='ABCLU3T2MSB'
#         leave_type='ABCKQUYW4ES'
#         token = request.session['user_token']
#         MSID = get_service_plan('get availablebalance')
#         if MSID is None:
#                 print('MISID not found')
#         payload_form = {
#             "leave_type":leave_type,
#         }
#         data={
#                 'ms_id':MSID,
#             'ms_payload':payload_form
#         }

#         json_data = json.dumps(data)
#         print("data=====", json_data)
#         response = call_post_method_with_token_v2(BASEURL,ENDPOINT,json_data,token)
#         av= response['data'][0]['available_balance']
#         print('avvvvvvvvvvvvvv',av)

#         return render(request, "attendance_report.html", )
#     except Exception as error:
#         return render(request,'500.html',{'error':error})



