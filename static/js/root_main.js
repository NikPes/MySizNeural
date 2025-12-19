$(function () {
    //get data off server in first launch page
    $('.bodyTable').each(function(){
        if ($(this).data('page') == 'load'){
            var self = this;
            let counttable = parseInt($(self).data('counttable'));
            if(0 < counttable) {
                $(self).data('page', '0');
                loadBodyDataTable(self);
                BuildButtonNavigation(self);
            };
        };
    });
    BuildButtonAdd();

// attention user of import division, position and working
    $(".link_import_working").on('click', function () {
        clearModal();
        $('#modal_title').text('Внимание!!!!!');
        var txt = "<p>При импорте работников будут обновлены данные по:</p>\n";

        txt = txt + "<p>подразделениям, должностям, работникам.</p>\n"+
            "<p>Это приведет к удалению информации по:</p>\n"+
            "<p>размерам работников, привязке к группам СИЗ и т.д.</p>\n"+
            "<p>Данную операцию рекомендуется проводить один раз</p>\n"+
            "<p>при первоначальной настройке базы данных</p>\n"+
            "<p></p>\n"+
            "<h2 style='color: red'>Вы уверены что хотите продолжить???</h2>\n";

        $('#modal_container').append( txt );

        $('#modal_bottom').append( "<button id='submit_modal' class='submit'>Прочитано</button>\n"+
            "<button id='button_modal_close' class='chancel'>Отмена</button>");
        openModal();
        //Отправляем данные в таблицу для редакции
        $('#submit_modal').on('click', function (){
            clearModal();
            $('#modal_title').text('Укажите номера столбцов цифрами');
            let txt = "<p>Первый столбец это 0, второй 1 и т.д.</p>\n";

            txt = txt + "<table><tr>\n";
            txt = txt + "<td>Наименование подразделения:</td>\n"+
                "<td><input type='number' min='0' value='0'></td>\n";
            txt = txt + "</tr>\n";

            txt = txt + "<tr>\n";
            txt = txt + "<td>Наименование должности:</td>\n"+
                "<td><input type='number' min='0' value='3'></td>\n";
            txt = txt + "</tr>\n";

            txt = txt + "<tr>\n";
            txt = txt + "<td>ФИО работника:</td>\n"+
                "<td><input type='number' min='0' value='4'></td>\n";
            txt = txt + "</tr>\n";

            txt = txt + "<tr>\n";
            txt = txt + "<td>Табельный №:</td>\n"+
                "<td><input type='number' min='0' value='5'></td>\n";
            txt = txt + "</tr></table>\n";

            $('#modal_container').append( txt );

            $('#modal_bottom').append( "<button id='submit_modal1' class='submit'>Обновить</button>\n"+
                "<button id='button_modal_close2' class='chancel'>Отмена</button>");

            $('#submit_modal1').on('click', function (){
                $(".button_import_working").val('');
                $('.button_import_working').click();
                openModal();
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close2').on('click', function () {
                openModal();
            });
            
        });

        //кнопка закрытия без сохранения
        $('#button_modal_close').on('click', function () {
            stop_interval();
            openModal();
        });

    });

// Get file user
    $(".button_import_working").on('change',function(){
        let goto = $('#url_send_file').val();
        let stop_thread = $('#url_stop_thread').val();
        var input = $(".button_import_working");
        var myFormData = new FormData();
        myFormData.append('file', input.prop('files')[0]);

        clearModal();
        $('#modal_title').text('Дождитесь завершения импорта!');

        let txt = "<div class='progressbar'>\n"+
                "<span class='set_bar' style='width: 0%'></span>\n"+
                "</div>";
        $('#modal_container').append( txt );
        openModal();
        $.ajax({
            url: goto,
            type: 'POST',
            cache: false,
            // отключаем обработку передаваемых данных, пусть передаются как есть
            processData: false,
            // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
            contentType: false,
            data: myFormData,
        }).done(function() {
            var IntervalLoad = setInterval(function myInterval(){
                let url_progress = $('#url_progress').val();
                $.ajax({
                    url: url_progress,
                    type: "POST",
                    data: JSON.stringify({'message' : 'get progress'}),
                    contentType: "application/json; charset=utf-8"
                }).done(function(data) {
                    let progress_index = data['progress'];
                    $('#modal_title').text('Дождитесь завершения импорта!   '+progress_index+'%'+data['action']);
                    $('.set_bar').css('width', progress_index+'%');
                    if (data['action'] == 'stoped') {
                        openModal();
                        clearInterval(IntervalLoad);
                    };
                });
            }, 5000);
        });
        
    });

});


function myInterval(){
    let url_progress = $('#url_progress').val();
    $.ajax({
        url: url_progress,
        type: "POST",
        data: JSON.stringify({'message' : 'get progress'}),
        contentType: "application/json; charset=utf-8"
        }).done(function(data) {
            progress_index = data['progress'];
            $('#modal_title').text('Дождитесь завершения импорта!   '+progress_index+'%'+data['action']);
            $('.set_bar').css('width', progress_index+'%');
            if (data['action'] == 'stoped') {
                openModal();
                clearInterval(IntervalLoad);
                };
            });
};


//очищаем модальное окно
function clearModal(){
    $('#modal_container').empty();
    $('#modal_bottom').empty();
};


//Открытие модального окна
var isInit = false;
function openModal() {
    var elModal  = document.querySelector('#ModalWindow');
    if(isInit == false) {
        isInit = true;
        document.querySelector('.prefix-close').addEventListener('click', function(event) {
            clearModal();
            event.preventDefault();
            elModal.classList.toggle('active');
        });
    };
    elModal.classList.toggle('active');
};


//формируем модальные окна для кнопок add
function BuildButtonAdd(){
    $('.addButton').on('click', function () {
        clearModal();
        let goto = $('#url_add').val();
        let self = $(this).parent().next().next();
        let table = $(self).data('table');
        if (table == 'user') {
            $('#modal_title').text('Добавляем пользователя:');
            var txt = "<div style='width: 100%' class='form-group'>\n";

            txt = txt + "<h3 style='margin-bottom: -5px'>Имя пользователя:</h3>\n"+
                "<input class='form-control' id='input_name_user' autocomplete='off' type='text' value=''>\n";

            txt = txt + "<h3 style='margin-bottom: -5px'>Пароль пользователя:</h3>\n" +
                "<input class='form-control' id='input_password_user' autocomplete='off' type='text' value=''>\n";

            txt = txt + "<h3 style='margin-bottom: -5px'>Доступ пользователя:</h3>\n" +
                "<input class='form-control' id='input_right_user' autocomplete='off' type='text' value=''>\n";

            txt = txt + "<div style='width=250px;'>\n"+
                    "<h3 style='margin-bottom: -5px; width: 100px; float: left;' class='test'>Статус пользователя:</h3>\n"+
                    "<section class='container'>\n"+
                    "<div class='dropdown'>\n"+
                    "<select class='dropdown-select'>\n";

            txt = txt + "<option selected value='root'>root</option>\n"+
                "<option value='admin'>admin</option>\n"+
                "<option value='user'>user</option>\n";

            txt = txt + "</select></div></section>\n"+
                "</div>\n";

            txt = txt + "</div>";
            $('#modal_container').append( txt );

            $('#modal_bottom').append( "<button id='submit_modal' class='submit'>Добавить</button>\n"+
                "<button id='button_modal_close' class='chancel'>Отмена</button>");

            //Отправляем данные в таблицу для редакции
            $('#submit_modal').on('click', function () {
                let LoginUser = $('#input_name_user').val();
                let PasswordUser = $('#input_password_user').val();
                let RightUser = $('#input_right_user').val();
                let StatusUser = $('#StatusUser').val();
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'table' : table,
                                            'LoginUser' : LoginUser,
                                            'PasswordUser' : PasswordUser,
                                            'StatusUser' : StatusUser,
                                            'RightUser' : RightUser}),
                    contentType: "application/json; charset=utf-8"
                }).done(function(data) {
                        if (data['action'] == 'error'){
                            if (data['status'] == 'root'){
                                alert('У вас не достаточно прав для создания пользователя с данными правами');
                            };
                            alert('Что то пошло не так :(');
                        }
                        else {
                            $(self).data('counttable', data['count']);
                            loadBodyDataTable(self);
                            BuildButtonNavigation(self);
                        };
                        
                    });
                openModal();
            });
        };
        //кнопка закрытия без сохранения
        $('#button_modal_close').on('click', function () {
            openModal();
        });
        openModal();
    });
    
};


// generate function click for button DELETE in table
function BuildButtonDelete() {
// берем данные из строки таблицы и пихаем в модальное окно
    $('.delete_table').on('click', function () {
        let objectid = $(this).parent().parent().data('id');
        let table = $(this).parent().parent().data('table');
        let goto = $('#url_delete').val();
        let self = $(this).parent().parent().parent();
        let row = $(this).parent().parent().children('#row');
        clearModal();
        if (table == 'user') {
            $( row ).each(function() {
                $('#modal_title').text('Вы действительно хотите удалить?:');
                var txt = "<div style='width: 100%' class='form-group'>\n";
                switch ($( this ).data('edit')) {
                    case 'LoginUser':
                        txt = txt + "<h3 style='margin-bottom: -5px'>Пользователя:</h3>\n"+
                            "<input class='form-control' autocomplete='off' type='text' value='"+ $( this ).text()+"'>\n";
                        break;
                    case 'StatusUser':
                        txt = txt + "<h3 style='margin-bottom: -5px'>Статус пользователя:</h3>\n" +
                            "<input class='form-control' autocomplete='off' type='text' value='"+ $( this ).text()+"'>\n";
                        break;
                };
                txt = txt + "</div>";
                $('#modal_container').append( txt );
            });
            $('#modal_bottom').append( "<button id='submit_modal' class='submit'>Удалить</button>\n"+
                "<button id='button_modal_close' class='chancel'>Отмена</button>");
            
            //Отправляем данные в таблицу для редакции
            $('#submit_modal').on('click', function () {
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'table' : table, 'objectid' : objectid}),
                    contentType: "application/json; charset=utf-8"
                }).done(function(data) {
                        $(self).data('counttable', data['count']);
                        loadBodyDataTable(self);
                        BuildButtonNavigation(self);
                    });
                openModal();
            });
        };
        //кнопка закрытия без сохранения
        $('#button_modal_close').on('click', function () {
            openModal();
        });
        openModal();

    }); 
};



// generate function click for button EDIT in table
function BuildButtonEdit() {
// берем данные из строки таблицы и пихаем в модальное окно
    $('.edit_table').on('click', function () {
        var id = $(this).parent().parent().data('id');
        var table = $(this).parent().parent().data('table');
        var row = $(this).parent().parent().children('#row');
        var goto = $('#url_edit').val();
        clearModal();
        //для таблицы User
        if (table == 'user') {
            $( row ).each(function() {
                $('#modal_title').text('Редактируем пользователя:');
                let txt = "<div style='width: 100%' class='form-group'>\n";
                switch ($( this ).data('edit')) {
                    case 'LoginUser':
                        txt = txt + "<h3 style='margin-bottom: -5px'>Имя пользователя:</h3>\n" +
                            "<input class='form-control' id='input_name_user' autocomplete='off' type='text' value='"+ $( this ).text()+"'>\n" +
                            "<h3 style='margin-bottom: -5px'>Пароль пользователя:</h3>\n" +
                            "<input class='form-control' id='input_password_user' autocomplete='off' type='text' value=''>\n";
                        break;
                    case 'RightUser':
                        txt = txt + "<h3 style='margin-bottom: -5px'>Доступ пользователя:</h3>\n" +
                            "<input class='form-control' id='input_right_user' autocomplete='off' type='text' value='"+ $( this ).text()+"'>";
                        break;
                    case 'StatusUser':
                        txt = txt + "<div style='width=250px;'>\n"+
                            "<h3 style='margin-bottom: -5px; width=100px; float: left;' class='test'>Статус пользователя:</h3>\n"+
                            "<section class='container'>\n"+
                            "<div class='dropdown'>\n"+
                            "<select id='StatusUser' class='dropdown-select'>\n";
                        switch ($( this ).text()) {
                            case 'root':
                                txt = txt + "<option selected value='root'>root</option>\n" +
                                    "<option value='admin'>admin</option>\n" +
                                    "<option value='user'>user</option>\n";
                                break;
                            case 'admin':
                                txt = txt + "<option value='root'>root</option>\n" +
                                    "<option selected value='admin'>admin</option>\n" +
                                    "<option value='user'>user</option>\n";
                                break;
                            case 'user':
                                txt = txt + "<option value='root'>root</option>\n" +
                                    "<option value='admin'>admin</option>\n" +
                                    "<option selected value='user'>user</option>\n";
                                break;
                        }
                        txt = txt + "</select></div></section>\n"+
                            "</div>\n";
                        break;

                }
                txt = txt + "</div>";
                $('#modal_container').append( txt );
            });

            $('#modal_bottom').append( "<button id='submit_modal' class='submit'>Сохранить</button>\n"+
                "<button id='button_modal_close' class='chancel'>Отмена</button>");

            //send data in server
            $('#submit_modal').on('click', function () {
                let LoginUser = $('#input_name_user').val();
                let PasswordUser = $('#input_password_user').val();
                let RightUser = $('#input_right_user').val();
                let StatusUser = $('#StatusUser').val();
                if (!(LoginUser.trim() == '') && !(PasswordUser.trim() == '')){
                    $.ajax({
                        url: goto,
                        type: "POST",
                        data: JSON.stringify({'id' :id, 'table' : table,
                                            'LoginUser' : LoginUser,
                                            'PasswordUser' : PasswordUser,
                                            'StatusUser' : StatusUser,
                                            'RightUser' : RightUser}),
                        contentType: "application/json; charset=utf-8"
                    }).done(function(data) {
                            if (data['action'] =='success') {
                                $(row).each(function () {
                                    switch ($(this).data('edit')) {
                                        case 'LoginUser':
                                            $(this).text(data['LoginUser']);
                                            break;
                                        case 'StatusUser':
                                            $(this).text(data['StatusUser']);
                                            break;
                                        case 'RightUser':
                                            $(this).text(data['RightUser']);
                                            break;
                                    };
                                });
                            };
                        });
                }
                else {
                    alert('не заполнено одно из полей');
                    return;
                };
                openModal();
            });
        };

        //кнопка закрытия без сохранения
        $('#button_modal_close').on('click', function () {
            openModal();
        });
        openModal();
    });

};


//get data for table off server

function loadBodyDataTable(self){
    let goto = $('#url_choice_data_list').val();
    let page = parseInt($(self).data('page'));
    let table = $(self).data('table');
    let inPage = parseInt($(self).data('inpage'));
    // $('#test').text(goto);
    $.ajax({
        url: goto,
        type: "POST",
        data: JSON.stringify({
            'page': page,
            'table': table,
            'inPage': inPage,
        }),
        contentType: "application/json; charset=utf-8"
    }).done(function(data) {
            if (data['action'] == 'success') {
                $(self).children().remove();
                if (data['cell'] == '3') {
                    let np = page * inPage;
                    let id = '';
                    let cell1 = '';
                    let cell2 = '';
                    let cell3 = '';
                    let i = 0;
                    $.each(data['data'], function() {
                        $.each(data['data'][i], function(key, val) {
                            switch (key) {
                                case 'id':
                                    id = val;
                                    break;
                                case 'cell1':
                                    cell1 = val;
                                    break;
                                case 'cell2':
                                    cell2 = val;
                                    break;
                                case 'cell3':
                                    cell3 = val;
                                    break;
                            };
                        });
                        ++np;
                        var txt = "<tr data-id=" + id + " data-table=" + table +">\n";
                        txt = txt + "   <td>" + np + "</td>\n";
                        txt = txt + "   <td id='row' data-edit='LoginUser'>" + cell1 + "</td>\n";
                        txt = txt + "   <td id='row' data-edit='StatusUser'>" + cell2 + "</td>\n";
                        txt = txt + "   <td id='row' data-edit='RightUser'>" + cell3 + "</td>\n";
                        txt = txt + "   <td>\n";
                        txt = txt + "       <a class='edit_table' style='text-decoration: none;'>\n";
                        txt = txt + "           <span class='material-icons button edit'>edit</span>\n";
                        txt = txt + "       </a>\n";
                        txt = txt + "       <a class='delete_table' style='text-decoration: none;'>\n";
                        txt = txt + "           <span class='material-icons button delete'>delete</span>\n";
                        txt = txt + "       </a>\n";
                        txt = txt + "   </td>\n";
                        txt = txt + "</tr>\n";
                        $(self).append(txt);
                        ++i;
                    });
                    BuildButtonEdit();
                    BuildButtonDelete();
                };
            };
        });
};


//generate button change data list in table
function BuildButtonNavigation(self){
    let counttable = parseInt($(self).data('counttable'));
    let blockNav = $(self).next().children().children().children();
    let inPage = parseInt($(self).data('inpage'));
    let page = parseInt($(self).data('page'));
    $(blockNav).children().remove();
    let sheet = Math.ceil(counttable/inPage);
    // $('#test').text('begin')
    sheet=sheet-1;
    let txt = "";

    if (sheet<8){
        txt = AddPrevButton(txt);

        for (var i = 0; i <= sheet; i++){
            if (!(i == page)){
                txt = AddOtherButton(txt, parseInt(i));
            }
            else {
                txt = AddCurrentButton(txt, page);
            };
        };
        txt = AddNextButton(txt);
        $(blockNav).append(txt);
    };

    if (8<=sheet){
        txt = AddPrevButton(txt);

        for (var i = 0; i <= sheet; i++){
            if (i == page && i<3){
                if (i == 0){
                    txt = AddCurrentButton(txt, page);
                    txt = AddOtherButton(txt, parseInt(i+1));
                    txt = AddOtherButton(txt, parseInt(i+2));
                };
                if (i == 1){
                    txt = AddOtherButton(txt, parseInt(i-1));
                    txt = AddCurrentButton(txt, page);
                    txt = AddOtherButton(txt, parseInt(i+1));
                };
                if (i == 2){
                    txt = AddOtherButton(txt, parseInt(i-2));
                    txt = AddOtherButton(txt, parseInt(i-1));
                    txt = AddCurrentButton(txt, page);
                    txt = AddOtherButton(txt, parseInt(i+1));
                };

                txt = AddScipButton(txt);
                txt = AddOtherButton(txt, parseInt(sheet));
            };

            if (i == page && i>2 && i<sheet-2){
                txt = AddOtherButton(txt, parseInt(0));
                txt = AddScipButton(txt);
                txt = AddOtherButton(txt, parseInt(i-1));
                txt = AddCurrentButton(txt, page);
                txt = AddOtherButton(txt, parseInt(i+1));
                txt = AddScipButton(txt);
                txt = AddOtherButton(txt, parseInt(sheet));

            };

            if (i == page && i>sheet-3){

                if (i == sheet-2){
                    txt = AddOtherButton(txt, parseInt(0));
                    txt = AddScipButton(txt);
                    txt = AddOtherButton(txt, parseInt(i-1));
                    txt = AddCurrentButton(txt, page);
                    txt = AddOtherButton(txt, parseInt(i+1));
                    txt = AddOtherButton(txt, parseInt(i+2));
                };

                if (i == sheet-1){
                    txt = AddOtherButton(txt, parseInt(0));
                    txt = AddScipButton(txt);
                    txt = AddOtherButton(txt, parseInt(i-1));
                    txt = AddCurrentButton(txt, page);
                    txt = AddOtherButton(txt, parseInt(i+1));
                };

                if (i == sheet){
                    txt = AddOtherButton(txt, parseInt(0));
                    txt = AddScipButton(txt);
                    txt = AddOtherButton(txt, parseInt(i-2));
                    txt = AddOtherButton(txt, parseInt(i-1));
                    txt = AddCurrentButton(txt, page);
                };

            };

        };
    txt = AddNextButton(txt);
    $(blockNav).append(txt);

    };

    //привязываем функции к кнопкам навигации
    $($(blockNav).children()).each(function(){
        if ($(this).children().data('init') == 'num'){
                $($(this).children()).on('click', function () {
                    let newPage = parseInt($(this).text());
                    if (!(page == newPage)){
                        let self = $(this).parent().parent().parent().parent().parent().prev();
                        $(self).data('page', newPage);
                        loadBodyDataTable(self);
                        BuildButtonNavigation(self);
                    };
                });
        };

        if ($(this).children().data('init') == 'prev'){
                $($(this).children()).on('click', function () {
                    if (0<page){
                        let newPage = page - 1;
                        let self = $(this).parent().parent().parent().parent().parent().prev();
                        $(self).data('page', newPage);
                        loadBodyDataTable(self);
                        BuildButtonNavigation(self);
                    };
                });
        };

        if ($(this).children().data('init') == 'next'){
                $($(this).children()).on('click', function () {
                    if (page<(sheet)){
                        let newPage = page + 1;
                        let self = $(this).parent().parent().parent().parent().parent().prev();
                        $(self).data('page', newPage);
                        loadBodyDataTable(self);
                        BuildButtonNavigation(self);
                    };
                });
        };
    });
};

function AddPrevButton(txt){
    // txt = txt + "<li>\n";
    // txt = txt + "<a data-init='prev' style='background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699),"+
    //     " color-stop(1, #004a99)); cursor: pointer'>Previous</a></li>\n";
    return txt
};

function AddNextButton(txt){
    // txt = txt + "<li>\n";
    // txt = txt + "<a data-init='next' style='background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699),"+
    //     " color-stop(1, #004a99)); cursor: pointer'>Next</a></li>\n";
    return txt
};
function AddScipButton(txt){
    txt = txt + "<li>\n";
    txt = txt + "   <a data-init='...' style='text-decoration: none; "+
        "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #406699), color-stop(1, #404a99))'>...</a>\n";
    txt = txt + "</li>\n";
    return txt
};

function AddCurrentButton(txt, num){
    txt = txt + "<li>\n";
    txt = txt + "   <a data-init='num' style='text-decoration: none; "+
        "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #990018), color-stop(1, #7f0017))'>"+
        num +"</a>\n";
    txt = txt + "</li>\n";
    return txt
};

function AddOtherButton(txt, num){
    txt = txt + "<li>\n";
    txt = txt + "   <a data-init='num' style='text-decoration: none; cursor: pointer;"+
        "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699), color-stop(1, #004a99))'>"+
        num +"</a>\n";
    txt = txt + "</li>\n";
    return txt
};