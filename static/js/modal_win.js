class CreateModal {
    constructor() {
        this.title = $('#modal_title');
        this.container = $('#modal_container');
        this.foot = $('#modal_bottom');
    };

    firstTools(){
        let currentModal = this;
        //button close modal window 'X'
       $('.prefix-close').on('click', function() {
           currentModal.showModal(false);
       })
    };

    //clear modal_container
    clearModal() {
        this.container.empty();
        this.foot.empty();
    };

    //power management modal window
    showModal(boo){
        if (boo){
            $('#ModalWindow').toggleClass('active', true);
        }
        else{
            $('#ModalWindow').toggleClass('active', false);
        }
    };

    generateModalForAdd(objectAdd) {
        let goto = objectAdd.urlGetInfoToAdd;
        let idMaster = objectAdd.idMaster;
        let title = this.title;
        let container = this.container;
        let nameTableInBase = objectAdd.nameTableInBase;
        let modal = this;
        let txt = '';
        $.ajax({
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'idMaster': idMaster}),
            contentType: "application/json; charset=utf-8"
        }).done(function(data) {
            if (data['master'] !== undefined) {
                modal.clearModal();
                title.text('');
                title.append( '<div>' + data['title'] + '</div><div>' + data['master'] + '</div>');
                let order = data['order'];
                let list_tab_name = data['list_tab_name'];
                let dataGet = data['data'];
                let typeField = data['type_field'];
                let nameField = '';
                let i = 0;
                let k = 0;
                let iter = 0;
                let heights = 0;
                    txt = '<div id="div" style="height: 50px; overflow-y: auto;">\n';
                    txt = txt + '<table id="tableModal" class="table_modal"></table>\n';
                    txt = txt + '</div>\n';
                    container.append(txt);

                $.each(dataGet, function() {
                    let objects = _.pick(dataGet[iter], order);
                    $.each(objects, function(keys,values) {
                        i = 0;
                        $.each(list_tab_name, function() {
                            $.each(list_tab_name[i], function(key, value) {
                                if (keys === key){nameField = value}
                            });
                            ++i;
                        });
                        i = 0;
                        $.each(typeField, function() {
                            $.each(typeField[i], function(key,value){
                                if (keys === key){
                                    heights = heights + 68;
                                    if (value === 'inputField'){
                                        txt = '<tr data-idEdit="">\n';
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='inputField' style='width: 100%' data-field='" +
                                            keys + "' autocomplete='off' type='text' value='"+values+"'" +
                                            " onkeydown=''></td>\n";
                                        // if (event.keyCode === 222) return false
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'floatField'){
                                        txt = '<tr data-idEdit="">\n';
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='floatField' style='width: 100%; padding-left: 6px' data-field='" +
                                            keys + "' autocomplete='off' type='number' step='0.01' value='"+values+"'" +
                                            " onkeydown=''></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dateField'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='dateField' style='width: 100%; height: 15px;'" +
                                            " data-field='" + keys + "' autocomplete='off' type='date' value='" +
                                            values + "' placeholder='dd-mm-yyyy'></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'intField'){
                                        heights = heights + 68;
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='intField' style='width: 100%; padding-left: 6px' data-field='" +
                                            keys + "' autocomplete='off' type='number' step='any' value='"+values+"'" +
                                            " onkeydown='if ((event.keyCode < 37 && event.keyCode !== 8) || " +
                                            " (event.keyCode > 57)) return false'></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropMaster'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container-master'>\n" +
                                                    "<div class='drop-master'>\n" +
                                                    "<select class='dropdown-master' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_all, drops) {
                                                    if (Field === keys){
                                                        if (drops === values){
                                                            txt = txt + "<option selected value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });
                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropSlave'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container-slave'>\n" +
                                                    "<div class='drop-slave'>\n" +
                                                    "<select class='dropdown-slave' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_all_siz, drops) {
                                                    if (Field === keys){
                                                        if (drops === values){
                                                            txt = txt + "<option selected value='" + id_all_siz + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_all_siz + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });
                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropField'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container'>\n" +
                                                    "<div class='dropdown'>\n" +
                                                    "<select class='dropdown-select' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_all, drops) {
                                                    if (Field === keys){
                                                        if (drops === values){
                                                            txt = txt + "<option selected value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });
                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'checkList'){
                                        let k = 0;
                                        txt = '';
                                        $.each(data['check_list'], function(){
                                            $.each(data['check_list'][k], function(key, item) {
                                                // if (key === keys) {
                                                    $.each(item, function(checked, text){
                                                        txt = txt +'<tr>';
                                                        if (checked === 'true') {
                                                            txt = txt + '<td class="checkRow" data-id_pos="'+key+'"><input type="checkbox" checked></td>\n';
                                                            txt = txt + '<td>'+ text +'</td>\n';
                                                        } else {
                                                            txt = txt + '<td class="checkRow" data-id_pos="'+key+'"><input type="checkbox"></td>\n';
                                                            txt = txt + '<td>'+ text +'</td>\n';
                                                        }
                                                        txt = txt +'</tr>';
                                                        heights = heights + 30
                                                    });
                                                // }
                                            });
                                            ++k;
                                        });
                                    }

                                    $('#tableModal').append(txt);
                                    if (heights > 500) {heights = 500}
                                    $('#div').height(heights+'px');
                                }

                            });
                            ++i;
                        });
                    });
                    ++iter;
                });
                $('.dropdown-master').on('change', function(){
                    let id_master = $(this).val();
                    let goto = objectAdd.urlDropMasterChange;
                    let nameTableInBase = objectAdd.nameTableInBase;
                    let txt = '';
                    $.ajax({
                        url: goto,
                        type: "POST",
                        data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                                    'id_master': id_master}),
                        contentType: "application/json; charset=utf-8"
                    }).done(function(data) {
                        $('.dropdown-slave').children().remove();
                        $.each(data['drop_field'], function(key, val) {
                            $.each(val, function(keys, value) {
                                txt = "<option value='" + keys + "'>" + value + "</option>\n";
                                $('.dropdown-slave').append(txt);
                            });

                        })
                    });
                });
                $('.dropdown-master').trigger('change');
                modal.buildButtonAddChancel(objectAdd, idMaster);
                modal.showModal(true);

            }
            else alert('Не определена принадлежность вставки, выберите куда вставляем')

        });



    };

    buildButtonAddChancel(objectAdd, idMaster) {
        let currentModal = this;
        let sendData = [];
        let checkListSend = {};
        let send = {};
        let goto = objectAdd.urlNewRecord;
        // $('#test').text(objectAdd.nameTableInBase);
        let nameTableInBase = objectAdd.nameTableInBase;
        this.foot.append( '<button id="button_submit_modal" class="submit" style="float: left;">Добавить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
        $('#button_modal_close').on('click', function () {
            currentModal.showModal(false);
        });

        $('#button_submit_modal').on('click', function () {

            $('.inputField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.intField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.floatField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.dropdown-select').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.dropdown-master').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.dropdown-slave').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.dateField').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.checkRow').each (function () {
                if ($(this).children().prop('checked')){
                    // $('#test').text($('#test').text()+$(this).data('id_pos')+$(this).children().prop('checked'));
                    checkListSend[$(this).data('id_pos')] = true;
                }
            });

            sendData = send;

            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                            'dataInput': sendData,'checkList': checkListSend, 'idMaster': idMaster}),
                contentType: "application/json; charset=utf-8"
            }).done(function(data) {
                let valid = data['valid'];
                let boo = false;
                // $('#test').text(valid);
                $('.notValid').each(function () {
                    $(this).text('');
                });
                $.each(valid[0], function (key, value) {
                    $.each(value, function (keys, values) {
                        $('.notValid').each(function () {
                            if ($(this).data('field') === keys){
                                $(this).text(values);
                            }
                        });
                        if (keys === 'valid'){boo = values;  }

                    });
                });
                if (boo){
                    objectAdd.getDataTable();
                    objectAdd.generateEditButton();
                    objectAdd.generateDeleteButton();
                    currentModal.showModal(false);
                }
                else {return false;}
            });
            currentModal.showModal(true);
        });

    };

    generateModalForEdit(objectEdit, idEdit) {
        let goto = objectEdit.urlGetRecordToEdit;
        let title = this.title;
        let container = this.container;
        let nameTableInBase = objectEdit.nameTableInBase;
        this.clearModal();
        // $('#test').text(goto);
        let txt = '';
        $.ajax({
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'idEdit': idEdit}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                title.text('');
                title.append( '<div>' + data['title'] + '</div><div>' + data['master'] + '</div>');
                let order = data['order'];
                let list_tab_name = data['list_tab_name'];
                let dataGet = data['data'];
                let typeField = data['type_field'];
                let nameField = '';
                let i = 0;
                let iter = 0;
                let k = 0;
                let heights = 0;
                txt = '<div id="div" style="height: 50px; overflow-y: auto;">\n';
                txt = txt + '<table id="tableModal" class="table_modal"></table>\n';
                txt = txt + '</div>\n';
                container.append(txt);
                $.each(dataGet, function() {
                    let objects = _.pick(dataGet[iter], order);
                    $.each(objects, function(keys,values) {

                        i = 0;
                        $.each(list_tab_name, function() {

                            $.each(list_tab_name[i], function(key, value) {
                                if (keys === key){nameField = value}
                            });
                            ++i;
                        });
                        i = 0;
                        $.each(typeField, function() {
                            $.each(typeField[i], function(key,value){
                                if (keys === key){
                                    heights = heights + 68;
                                    if (value === 'inputField'){
                                        txt = '<tr data-idEdit="'+idEdit+'">\n';
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='inputField' style='width: 100%' data-field='" +
                                            keys + "' autocomplete='off' type='text' value='"+values+"'" +
                                            " onkeydown=''></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'floatField'){
                                        txt = '<tr data-idEdit="">\n';
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='floatField' style='width: 100%; padding-left: 6px' data-field='" +
                                            keys + "' autocomplete='off' type='text' min='0' step='0.01' value='"+values+"'" +
                                            " ></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'intField'){
                                        txt = '<tr data-idEdit="">\n';
                                        txt = txt + "<td style='width: 70px'>"+nameField+"</td>\n";
                                        txt = txt + "<td><input class='intField' style='width: 100%; padding-left: 6px' data-field='" +
                                            keys + "' autocomplete='off' type='number' min='0' step='any' value='"+values+"'" +
                                            " onkeydown='if ((event.keyCode < 37 && event.keyCode !== 8) || " +
                                            " (event.keyCode > 57)) return false'></td>\n";
                                        txt = txt + "</tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropMaster'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container-master'>\n" +
                                                    "<div class='drop-master'>\n" +
                                                    "<select class='dropdown-master' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_item, drops) {
                                                    if (Field === keys){
                                                        if (parseInt(id_item) === values){
                                                            txt = txt + "<option selected value='" + id_item + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_item + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });
                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropSlave'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container-slave'>\n" +
                                                    "<div class='drop-slave'>\n" +
                                                    "<select class='dropdown-slave' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_item, drops) {
                                                    if (Field === keys){
                                                        if (parseInt(id_item) === values){
                                                            txt = txt + "<option selected value='" + id_item + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_item + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });
                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }
                                    if (value === 'dropField'){
                                        txt = "<tr data-idEdit=''>\n";
                                        txt = txt + "<td>" + nameField + "</td>\n";
                                        k = 0;
                                        txt = txt + "<td><section class='container'>\n" +
                                                    "<div class='dropdown'>\n" +
                                                    "<select class='dropdown-select' data-field='" + keys + "'>\n";
                                        $.each(data['drops'], function (ke, item) {
                                            k = 0;
                                            $.each(item, function (Field, drop) {
                                                $.each(drop, function (id_all, drops) {
                                                    //id_all this id in list for item
                                                    if (Field === keys){
                                                        // if (id_all === values){
                                                        if (parseInt(id_all) === values){
                                                            txt = txt + "<option selected value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        } else {
                                                            txt = txt + "<option value='" + id_all + "'>" +
                                                                drops + "</option>\n";
                                                        }
                                                    }
                                                    ++k;
                                                });
                                            });
                                        });

                                        txt = txt + "</select></div></section></td></tr>\n";
                                        txt = txt + "<tr style='color: crimson;'><td colspan='2' class='notValid' data-field='" +
                                            keys+"'></td></tr>"
                                    }


                                    // ---------
                                    if (value === 'checkList'){
                                        heights = 400;
                                        k = 0;
                                        txt = '';
                                        $.each(data['check_list'], function(){
                                            $.each(data['check_list'][k], function(key, item) {
                                                if (key === keys) {
                                                    $.each(item, function(checked, text){
                                                        txt = txt +'<tr>';
                                                        if (checked === 'true') {
                                                            txt = txt + '<td class="checkList"><input type="checkbox" checked></td>\n';
                                                            txt = txt + '<td>'+ text +'</td>\n';
                                                        } else {
                                                            txt = txt + '<td class="checkList"><input type="checkbox"></td>\n';
                                                            txt = txt + '<td>'+ text +'</td>\n';
                                                        }
                                                        txt = txt +'</tr>'
                                                    });
                                                }
                                            });
                                            ++k;
                                        });
                                    }
                                    if (value === 'dateField'){
                                        txt = '<tr data-idEdit="'+idEdit+'">\n';
                                        txt = txt + '<td style="width: 70px">'+nameField+'</td>\n';
                                        let date = new Date(values).toISOString().slice(0,10);
                                        // $('#test').text(date);
                                        txt = txt + '<td><input type="date" class="dateField" style="width: 100%; height: 15px;"' +
                                            ' data-field="' + keys + '" autocomplete="off" value="' +
                                            date + '" ></td>\n';
                                        // txt = txt + '<td><input class="dateField" style="width: 100%; height: 15px;"' +
                                        //     ' data-field="' + keys + '" type="date" value="05/05/2000"></td>\n';
                                        txt = txt + '</tr>\n';
                                        txt = txt + '<tr style="color: crimson;"><td class="notValid" data-field="' +
                                            keys+'"></td></tr>'

                                    }
                                    $("#dateField").val(new Date().toISOString().substring(0, 10));
                                    $('#tableModal').append(txt);
                                    if (heights > 500) {heights = 500}
                                    $('#div').height(heights+'px');
                                }

                            });
                            ++i;
                        });
                    });
                    ++iter;
                });
                $('.dropdown-master').on('change',function(){
                    let id_master = $(this).val();
                    let goto = objectEdit.urlDropMasterChange;
                    let nameTableInBase = objectEdit.nameTableInBase;
                    let txt = '';
                    $.ajax({
                        url: goto,
                        type: "POST",
                        data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                                    'id_master': id_master}),
                        contentType: "application/json; charset=utf-8",
                        success: function(data) {
                            $('.dropdown-slave').children().remove();
                            $.each(data['drop_field'], function (key, val) {
                                $.each(val, function (keys, value) {
                                    txt = "<option value='" + keys + "'>" + value + "</option>\n";
                                    $('.dropdown-slave').append(txt);
                                });

                            })
                        }
                    });
                });
                // $('.dropdown-master').trigger('change');
            }
        });

        this.buildButtonSaveChancel(objectEdit, idEdit);
        this.showModal(true);

    };

    buildButtonSaveChancel(objectEdit, idEdit){
        let currentModal = this;
        let sendData = {};
        let send = {};
        let goto = objectEdit.urlEditRecord;
        let nameTableInBase = objectEdit.nameTableInBase;
        this.foot.append( '<button id="button_submit_modal" class="submit" style="float: left;">Сохранить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
        $('#button_modal_close').on('click', function () {
            currentModal.showModal(false);
        });
        send['idEdit'] = idEdit;
        sendData = send;
        $('#button_submit_modal').on('click', function () {

            $('.inputField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.intField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.floatField').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.dropdown-select').each (function () {
                send[$(this).data('field')] = $(this).val();

            });
            $('.dropdown-master').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.dropdown-slave').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            $('.dateField').each (function () {
                send[$(this).data('field')] = $(this).val();
            });
            sendData = send;

            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                            'idEdit': idEdit,
                                            'dataInput': sendData}),
                contentType: "application/json; charset=utf-8"
            }).done(function(data) {
                let valid = data['valid'];
                let boo = false;
                // $('#test').text(valid);
                $('.notValid').each(function () {
                    $(this).text('');
                });
                $.each(valid[0], function (key, value) {
                    $.each(value, function (keys, values) {
                        $('.notValid').each(function () {
                            if ($(this).data('field') === keys){
                                $(this).text(values);
                            }
                        });
                        if (keys === 'valid'){boo = values;  }

                    });
                });
                if (boo){
                    objectEdit.getDataTable();
                    objectEdit.generateEditButton();
                    objectEdit.generateDeleteButton();
                    currentModal.showModal(false);
                }
                else {return false;}
            });

        });

    };

    generateModalForDelete(objectDelete, row){
        let goto = objectDelete.urlInfoDeleteRecord;
        let title = this.title;
        let container = this.container;
        let nameTableInBase = objectDelete.nameTableInBase;
        let idDelete = $(row).parent().parent().data('id');
        this.clearModal();
        let txt = '';
        let boo = false;
        $.ajax({
            url: goto,
            type: "POST",
            async: false,
            data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                        'idDelete': idDelete}),
            contentType: "application/json; charset=utf-8"
        }).done(function(data) {
            title.text(data['title']);
            txt = '<div id="div" style="height: 100px; overflow-y: auto;">\n';
            txt = txt + '<table id="tableModal" class="table_modal"></table>\n';
            txt = txt + '</div>\n';
            container.append(txt);
            boo = data['infoDelete'];

                let i = 0;
                $.each(data['data'], function (nots, dat) {
                    $.each(dat, function (item, sends) {
                        $.each(sends, function (key, value) {
                            txt = '<tr><td>' + value + '</td></tr>';
                        });
                        $('#tableModal').append(txt);
                        ++i;
                        if (i<10){
                            $('#div').height(i*25+80+'px');
                        }
                    });

                })

                $('#tableModal').append('<tr style="color: #f42323"><td style="text-align: center;' +
                                        ' font-weight: bold">Удаляем?</td></tr><tr style="color: #0e194e">' +
                                        '<td style="text-align: center; font-weight: bold">' +
                                        data['name_of_delete'] + '</td></tr>');
        });
        // if (boo === false){
            this.buildButtonDeleteChancel(objectDelete, idDelete);
        // }
        this.showModal(true);

    };

    buildButtonDeleteChancel(objectDelete, idDelete) {
        let currentModal = this;
        let goto = objectDelete.urlDeleteRecord;
        let nameTableInBase = objectDelete.nameTableInBase;
        this.foot.append( '<button id="button_submit_modal" class="submit" style="float: left;">Удалить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
        $('#button_modal_close').on('click', function () {
            currentModal.showModal(false);
        });
        $('#button_submit_modal').on('click', function () {
            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'nameTableInBase' : nameTableInBase,
                                            'idDelete': idDelete}),
                contentType: "application/json; charset=utf-8"
            }).done(function() {
                objectDelete.getDataTable();
                objectDelete.generateEditButton();
                objectDelete.generateDeleteButton();
                currentModal.showModal(false);
            });
        });
    };

}